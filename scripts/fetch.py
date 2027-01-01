#!/usr/bin/env python3
"""PLOSIIVE free data fetcher.

Sources (no key, no fee):
  * LiveScore public JSON feed  - fixtures, scores, half-time scores, leagues
  * BBC Sport / Sky Sports RSS  - football news headlines

Writes:
  data/history.json  - compact match database (results + fixtures)
  data/news.json     - headlines
  data/fetch-log.json
"""
import json
import os
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
EAT = timezone(timedelta(hours=3))
UA = "Mozilla/5.0 (compatible; PLOSIIVE/1.0; +https://abdouroblehdirir-cpu.github.io/plosiive)"
LS = "https://prod-public-api.livescore.com/v1/api/app/date/soccer/{d}/0"
FINISHED = {"FT", "AET", "AP", "AWD", "WO"}
# Live statuses that mean "played / in progress" -> keep as live, not final
LIVE = {"1H", "HT", "2H", "ET", "P", "BT", "LIVE", "INT"}


def get(url, timeout=25, tries=2):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(0.6 + i)
    raise last  # type: ignore[misc]


def eat_today():
    return datetime.now(EAT).date()


def fetch_day(date_str):
    """Return (date_str, list_of_rows, error_or_None)."""
    try:
        raw = get(LS.format(d=date_str.replace("-", "")))
        payload = json.loads(raw)
    except Exception as e:  # noqa: BLE001
        return date_str, [], str(e)
    rows = []
    for stage in payload.get("Stages") or []:
        league = f"{stage.get('Cnm') or ''} :: {stage.get('Snm') or ''}".strip(" :")
        if not league:
            league = stage.get("Scd") or "Unknown"
        country = stage.get("Cnm") or ""
        comp = stage.get("Snm") or ""
        ccd = stage.get("Ccd") or stage.get("Scd") or ""
        for ev in stage.get("Events") or []:
            t1 = (ev.get("T1") or [{}])[0]
            t2 = (ev.get("T2") or [{}])[0]
            if not t1.get("Nm") or not t2.get("Nm"):
                continue
            eid = str(ev.get("Eid") or "")
            if not eid:
                continue
            esd = str(ev.get("Esd") or "")
            ko = ""
            if len(esd) >= 12:
                ko = f"{esd[8:10]}:{esd[10:12]}"
            st = ev.get("Eps") or "NS"
            row = {
                "id": eid,
                "d": date_str,
                "ko": ko,
                "lg": league,
                "ct": country,
                "cp": comp,
                "cc": ccd,
                "h": t1.get("Nm"),
                "a": t2.get("Nm"),
                "hi": str(t1.get("ID") or ""),
                "ai": str(t2.get("ID") or ""),
                "st": st,
            }
            if st in FINISHED or st in LIVE:
                try:
                    row["hg"] = int(ev.get("Tr1"))
                    row["ag"] = int(ev.get("Tr2"))
                except (TypeError, ValueError):
                    pass
                try:
                    row["hh"] = int(ev.get("Trh1"))
                    row["ah"] = int(ev.get("Trh2"))
                except (TypeError, ValueError):
                    pass
            # penalty shoot-out info (for cup matches decided on penalties)
            if "Trp1" in ev:
                row["p1"], row["p2"] = ev.get("Trp1"), ev.get("Trp2")
            rows.append(row)
    return date_str, rows, None


def fetch_news():
    feeds = [
        ("BBC Sport", "https://feeds.bbci.co.uk/sport/football/rss.xml"),
        ("Sky Sports", "https://www.skysports.com/rss/11095"),
    ]
    items = []
    for src, url in feeds:
        try:
            raw = get(url, timeout=20)
            root = ET.fromstring(raw)
            for it in root.iter("item"):
                title = (it.findtext("title") or "").strip()
                link = (it.findtext("link") or "").strip()
                pub = (it.findtext("pubDate") or "").strip()
                desc = (it.findtext("description") or "").strip()
                desc = re.sub(r"<[^>]+>", "", desc)[:220]
                if title and link:
                    items.append({"src": src, "title": title, "link": link, "pub": pub, "desc": desc})
        except Exception as e:  # noqa: BLE001
            print(f"[warn] news {src}: {e}", file=sys.stderr)
    # de-duplicate and keep newest 18
    seen, out = set(), []
    for it in items:
        key = it["title"].lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(it)
    return out[:18]


def main():
    os.makedirs(DATA, exist_ok=True)
    hist_path = os.path.join(DATA, "history.json")
    history = {}
    if os.path.exists(hist_path):
        try:
            with open(hist_path, encoding="utf-8") as f:
                raw = json.load(f)
            # The file is stored as a list of rows, but older caches may hold a dict.
            if isinstance(raw, list):
                history = {str(r["id"]): r for r in raw if isinstance(r, dict) and r.get("id") is not None}
            elif isinstance(raw, dict):
                history = {str(k): v for k, v in raw.items() if isinstance(v, dict)}
        except Exception as e:  # noqa: BLE001
            print(f"[warn] history unreadable, rebuilding: {e}", file=sys.stderr)
            history = {}

    today = eat_today()
    full = "--bootstrap" in sys.argv
    if not full and len(history) < 15000:
        print("[fetch] history small -> running bootstrap window", flush=True)
        full = True
    # Always re-fetch recent days (late results + kick-off times), plus upcoming days.
    dates = set()
    for delta in range(-7, 8):
        dates.add((today + timedelta(days=delta)).isoformat())
    if full:
        start = today - timedelta(days=145)
        d = start
        while d <= today + timedelta(days=7):
            dates.add(d.isoformat())
            d += timedelta(days=1)

    dates = sorted(dates)
    print(f"[fetch] {len(dates)} day feeds, EAT today={today}")
    fetched = {}
    errors = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        for date_str, rows, err in ex.map(fetch_day, dates):
            if err:
                errors.append({"date": date_str, "error": err})
                print(f"[warn] {date_str}: {err}", file=sys.stderr)
            else:
                fetched[date_str] = rows

    # Merge. Rules:
    #  - rows for fetched days replace older rows with same id; finished results are never downgraded to NS.
    #  - erase fixtures older than 35 days in the past to keep the file small.
    cutoff_keep = (today - timedelta(days=200)).isoformat()
    prune_before = (today - timedelta(days=14)).isoformat()
    # days we successfully fetched: drop their old rows, then insert fresh rows
    for d in fetched:
        for k in [k for k, v in history.items() if v.get("d") == d]:
            del history[k]
    for d, rows in fetched.items():
        for r in rows:
            history[r["id"]] = r
    for k in [k for k, v in history.items() if v.get("d", "") < cutoff_keep]:
        del history[k]

    # Drop stale unplayed fixtures (old NS rows) that were not re-confirmed.
    stale = []
    for k, v in history.items():
        if v.get("d", "") < prune_before and v.get("st") in ("NS", "PST", "ABD", "CANC"):
            stale.append(k)
    for k in stale:
        del history[k]

    rows_all = list(history.values())
    rows_all.sort(key=lambda r: (r.get("d", ""), r.get("ko", "")))
    with open(hist_path, "w", encoding="utf-8") as f:
        json.dump(rows_all, f, ensure_ascii=False, separators=(",", ":"))

    finished = sum(1 for r in rows_all if "hg" in r and r.get("st") in FINISHED)
    fixtures = sum(1 for r in rows_all if r.get("st") == "NS" and r.get("d", "") >= today.isoformat())
    leagues = len({r.get("lg") for r in rows_all})
    news = fetch_news()
    with open(os.path.join(DATA, "news.json"), "w", encoding="utf-8") as f:
        json.dump({"updated": datetime.now(timezone.utc).isoformat(), "items": news}, f, ensure_ascii=False, indent=1)
    log = {
        "fetchedAt": datetime.now(timezone.utc).isoformat(),
        "eatToday": today.isoformat(),
        "daysFetched": len(dates),
        "errors": errors,
        "totalRows": len(rows_all),
        "finished": finished,
        "upcomingFixtures": fixtures,
        "leagues": leagues,
    }
    with open(os.path.join(DATA, "fetch-log.json"), "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=1)
    print(json.dumps(log, indent=1))


if __name__ == "__main__":
    main()
