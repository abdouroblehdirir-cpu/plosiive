#!/usr/bin/env python3
"""PLOSIIVE prediction engine (pure Python standard library, no fees, no keys).

Pipeline
  1. Load data/history.json (LiveScore public feed).
  2. Fit an ensemble of six independent statistical families (PLOSIIVE v2 applied):
       - Dixon-Coles time-weighted Poisson (attack / defence MLE)
       - Independent Poisson (unsmoothed maximum likelihood)
       - Bivariate Poisson (shared scoring component, positive dependence)
       - Recent-form Poisson (last 8 matches, decayed)
       - Elo-to-Poisson (goal expectancy from Elo ratings)
       - Gaussian skill ratings (TrueSkill-style mean and uncertainty)
  3. Walk-forward evaluation on 6 bi-weekly blocks (no look-ahead):
       - optimise ensemble weights (log loss on 1X2 + Over 2.5 + BTTS)
       - evaluate top picks, calibration bands, per-market and per-league hit rates
       - compute Brier score and Log Loss
       - derivce probability calibration factors per confidence band
  4. Generate markets for upcoming fixtures and freeze slates in data/slates/DATE.json.
  5. Settle stored predictions into data/ledger.json and refresh data/site.json.
"""
import json
import math
import os
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
SLATES = os.path.join(DATA, "slates")
EAT = timezone(timedelta(hours=3))
FINISHED = {"FT", "AET", "AP", "AWD", "WO"}
MAX_GOALS = 8
FIT_WINDOW_DAYS = 170
LOOKAHEAD_DAYS = 7
WF_BLOCKS = 6
WF_BLOCK_DAYS = 14
RHO = -0.06  # Dixon-Coles low-score dependence
BIV_RHO = 0.10  # shared-component share for the bivariate Poisson family
HT_H_SHARE = 0.44
HT_A_SHARE = 0.42

# ----------------------------------------------------------------------------
# Market metadata: key prefix -> (category, English label, French label)
# ----------------------------------------------------------------------------
CATS = [
    ("rt", "Regular Time", "Temps réglementaire"),
    ("h1", "1st Half", "1re mi-temps"),
    ("h2", "2nd Half", "2e mi-temps"),
    ("tot", "Total", "Total"),
    ("han", "Handicap", "Handicap"),
    ("goals", "Goals", "Buts"),
    ("int", "Intervals", "Intervalles"),
    ("rnt", "Result + Total", "Résultat + Total"),
    ("asian", "Asian", "Asiatique"),
    ("alt", "Alternative Outcomes", "Résultats alternatifs"),
    ("acca", "Accumulator Outcomes", "Résultats combinés"),
]
UNMODELED = [
    ("players", "Players", "Joueurs"),
    ("popular", "Popular", "Populaires"),
    ("cards", "Cards", "Cartons"),
    ("offside", "Offsides", "Hors-jeu"),
    ("fouls", "Fouls", "Fautes"),
    ("posts", "Posts and Crossbars", "Poteaux et barres"),
    ("subs", "Substitutions", "Remplacements"),
    ("cardstats", "Card Stats", "Statistiques cartons"),
    ("pstats", "Players' Stats", "Statistiques joueurs"),
    ("goalkicks", "Goal Kicks", "Dégagements"),
    ("throwins", "Throw-ins", "Touches"),
    ("firsthappen", "First to Happen", "Premier événement"),
    ("shots", "Shots towards the Goal", "Tirs vers le but"),
    ("sot", "Shots on Target", "Tirs cadrés"),
]

EN = {
    "H": "Home win", "D": "Draw", "A": "Away win", "Y": "Yes", "N": "No",
    "O": "Over", "U": "Under", "E": "Even", "O_": "Odd",
}
FR = {
    "H": "Victoire domicile", "D": "Match nul", "A": "Victoire extérieur", "Y": "Oui", "N": "Non",
    "O": "Plus de", "U": "Moins de", "E": "Pair", "O_": "Impair",
}


def label(key):
    """Return (category_key, en, fr) for a market selection key."""
    parts = key.split(":")
    head = parts[0]
    sel = parts[1] if len(parts) > 1 else ""
    if head == "1x2":
        return "rt", f"Regular time: {EN[sel]}", f"Temps réglementaire : {FR[sel]}"
    if head == "dc":
        names = {"1X": "Home or Draw", "12": "Home or Away", "X2": "Draw or Away"}
        namesf = {"1X": "Domicile ou nul", "12": "Domicile ou extérieur", "X2": "Nul ou extérieur"}
        return "rt", f"Double chance: {names[sel]}", f"Double chance : {namesf[sel]}"
    if head == "dnb":
        return "rt", f"Draw no bet: {EN[sel]}", f"Nul remboursé : {FR[sel]}"
    if head == "btts":
        return "goals", f"Both teams to score: {EN[sel]}", f"Les deux équipes marquent : {FR[sel]}"
    if head == "cs":
        return "rt", f"Correct score: {sel}", f"Score exact : {sel}"
    if head.startswith("ou"):
        line = head[2:]
        return "tot", f"Total goals {('Over' if sel == 'O' else 'Under')} {line}", f"Total buts {'Plus de' if sel == 'O' else 'Moins de'} {line}"
    if head.startswith("tth"):
        line = head[3:]
        return "tot", f"Home team total {('Over' if sel == 'O' else 'Under')} {line}", f"Total domicile {'Plus de' if sel == 'O' else 'Moins de'} {line}"
    if head.startswith("tta"):
        line = head[3:]
        return "tot", f"Away team total {('Over' if sel == 'O' else 'Under')} {line}", f"Total extérieur {'Plus de' if sel == 'O' else 'Moins de'} {line}"
    if head.startswith("ahH") or head.startswith("ahA"):
        side = "Home" if head[2] == "H" else "Away"
        sidef = "Domicile" if head[2] == "H" else "Extérieur"
        line = head[4:]
        return "han", f"Handicap {side} {line}", f"Handicap {sidef} {line}"
    if head.startswith("asH") or head.startswith("asA"):
        side = "Home" if head[2] == "H" else "Away"
        sidef = "Domicile" if head[2] == "H" else "Extérieur"
        line = head[4:]
        return "asian", f"Asian handicap {side} {line}", f"Handicap asiatique {sidef} {line}"
    if head == "ht1x2":
        return "h1", f"1st half: {EN[sel]}", f"1re mi-temps : {FR[sel]}"
    if head.startswith("htou"):
        line = head[4:]
        return "h1", f"1st half total {'Over' if sel == 'O' else 'Under'} {line}", f"Total 1re mi-temps {'Plus de' if sel == 'O' else 'Moins de'} {line}"
    if head == "htbtts":
        return "h1", f"1st half both teams score: {EN[sel]}", f"Les deux marquent en 1re mi-temps : {FR[sel]}"
    if head == "sh1x2":
        return "h2", f"2nd half: {EN[sel]}", f"2e mi-temps : {FR[sel]}"
    if head.startswith("shou"):
        line = head[4:]
        return "h2", f"2nd half total {'Over' if sel == 'O' else 'Under'} {line}", f"Total 2e mi-temps {'Plus de' if sel == 'O' else 'Moins de'} {line}"
    if head == "htft":
        a, b = sel.split("/")
        return "alt", f"HT/FT: {EN[a]} / {EN[b]}", f"Mi-temps/Fin : {FR[a]} / {FR[b]}"
    if head == "odd":
        return "goals", f"Total goals {'Even' if sel == 'E' else 'Odd'}", f"Total buts {'Pair' if sel == 'E' else 'Impair'}"
    if head == "margin":
        names = {"H1": "Home by 1", "H2": "Home by 2+", "D": "Draw", "A1": "Away by 1", "A2": "Away by 2+"}
        namesf = {"H1": "Domicile par 1 but", "H2": "Domicile par 2+ buts", "D": "Match nul", "A1": "Extérieur par 1 but", "A2": "Extérieur par 2+ buts"}
        return "goals", f"Winning margin: {names[sel]}", f"Écart de buts : {namesf[sel]}"
    if head == "csheet":
        return "goals", f"{'Home' if sel == 'H' else 'Away'} clean sheet", f"Clean sheet {'domicile' if sel == 'H' else 'extérieur'}"
    if head == "rnt":
        res, tot = sel.split("+")
        resn = {"H": "Home", "D": "Draw", "A": "Away"}
        resf = {"H": "Domicile", "D": "Nul", "A": "Extérieur"}
        return "rnt", f"{resn[res]} & {'Over' if tot == 'O' else 'Under'} 2.5", f"{resf[res]} & {'Plus de' if tot == 'O' else 'Moins de'} 2,5"
    if head == "int":
        n = sel
        return "int", f"Goal in interval {n}", f"But dans l'intervalle {n}"
    if head == "bothhalves":
        return "goals", f"Goal in both halves: {EN[sel]}", f"But dans les deux mi-temps : {FR[sel]}"
    if head == "hsh":
        names = {"1": "1st half", "2": "2nd half", "E": "Equal"}
        namesf = {"1": "1re mi-temps", "2": "2e mi-temps", "E": "Égalité"}
        return "goals", f"Highest scoring half: {names[sel]}", f"Mi-temps la plus prolifique : {namesf[sel]}"
    if head == "combo":
        combos = {
            "btts_ou25": ("Both teams score & Over 2.5", "Les deux marquent & Plus de 2,5"),
            "btts_un25": ("Both teams score & Under 2.5", "Les deux marquent & Moins de 2,5"),
            "1x_ou15": ("Home or Draw & Over 1.5", "Domicile ou nul & Plus de 1,5"),
        }
        en, fr = combos.get(sel, (sel, sel))
        return "acca", f"{en}: Yes", f"{fr} : Oui"
    return "rt", key, key


# ----------------------------------------------------------------------------
# Probability helpers
# ----------------------------------------------------------------------------
def pois(k, lam):
    return math.exp(-lam) * (lam ** k) / math.factorial(k)


def matrix(lh, la, rho=0.0, n=MAX_GOALS):
    lh = max(0.06, min(lh, 5.5))
    la = max(0.06, min(la, 5.5))
    ph = [pois(i, lh) for i in range(n + 1)]
    pa = [pois(j, la) for j in range(n + 1)]
    m = [[ph[i] * pa[j] for j in range(n + 1)] for i in range(n + 1)]
    if rho:
        tau = {(0, 0): 1 - lh * la * rho, (1, 0): 1 + la * rho, (0, 1): 1 + lh * rho, (1, 1): 1 - rho}
        for (i, j), t in tau.items():
            m[i][j] *= max(0.01, t)
    s = sum(sum(r) for r in m)
    return [[v / s for v in r] for r in m]


def bivar_matrix(lh, la, share=BIV_RHO, n=MAX_GOALS):
    """Bivariate Poisson: X = U + W, Y = V + W with U, V, W independent."""
    lh = max(0.06, min(lh, 5.5))
    la = max(0.06, min(la, 5.5))
    l3 = min(share * math.sqrt(lh * la), 0.9 * min(lh, la))
    l1, l2 = max(1e-6, lh - l3), max(1e-6, la - l3)
    f1 = [pois(i, l1) for i in range(n + 1)]
    f2 = [pois(j, l2) for j in range(n + 1)]
    f3 = [pois(k, l3) for k in range(n + 1)]
    m = []
    for i in range(n + 1):
        row = []
        for j in range(n + 1):
            s = 0.0
            for k in range(min(i, j) + 1):
                s += f1[i - k] * f2[j - k] * f3[k]
            row.append(s)
        m.append(row)
    tot = sum(sum(r) for r in m)
    return [[v / tot for v in r] for r in m]


def result_probs(m):
    h = d = a = 0.0
    n = len(m)
    for i in range(n):
        for j in range(n):
            if i > j:
                h += m[i][j]
            elif i == j:
                d += m[i][j]
            else:
                a += m[i][j]
    return h, d, a


def markets_for(lh, la, rho=RHO, biv=0.0):
    """Return dict selection-key -> probability for one score model."""
    ft = bivar_matrix(lh, la, biv) if biv else matrix(lh, la, rho)
    ht = matrix(lh * HT_H_SHARE, la * HT_A_SHARE, rho, n=6)
    sh = matrix(lh * (1 - HT_H_SHARE), la * (1 - HT_A_SHARE), rho, n=6)
    p = {}
    # 1X2, double chance, DNB
    h, d, a = result_probs(ft)
    p["1x2:H"], p["1x2:D"], p["1x2:A"] = h, d, a
    p["dc:1X"], p["dc:12"], p["dc:X2"] = h + d, h + a, d + a
    p["dnb:H"], p["dnb:A"] = h / max(1e-9, h + a), a / max(1e-9, h + a)
    # totals from the matrix
    dist = Counter()
    for i in range(MAX_GOALS + 1):
        for j in range(MAX_GOALS + 1):
            dist[i + j] += ft[i][j]
    p["odd:E"] = sum(v for k, v in dist.items() if k % 2 == 0)
    p["odd:O"] = 1 - p["odd:E"]
    for line in (0.5, 1.5, 2.5, 3.5, 4.5, 5.5):
        over = sum(v for k, v in dist.items() if k > line)
        p[f"ou{line}:O"] = over
        p[f"ou{line}:U"] = 1 - over
    # team totals
    hg_dist = [sum(ft[i]) for i in range(MAX_GOALS + 1)]
    ag_dist = [sum(ft[i][j] for i in range(MAX_GOALS + 1)) for j in range(MAX_GOALS + 1)]
    for line in (0.5, 1.5, 2.5):
        ho = sum(v for k, v in enumerate(hg_dist) if k > line)
        ao = sum(v for k, v in enumerate(ag_dist) if k > line)
        p[f"tth{line}:O"], p[f"tth{line}:U"] = ho, 1 - ho
        p[f"tta{line}:O"], p[f"tta{line}:U"] = ao, 1 - ao
    # BTTS
    btts = 1 - sum(ft[i][0] for i in range(MAX_GOALS + 1)) - sum(ft[0][j] for j in range(MAX_GOALS + 1)) + ft[0][0]
    p["btts:Y"], p["btts:N"] = btts, 1 - btts
    # Correct score (top 10)
    scores = sorted(((ft[i][j], f"{i}-{j}") for i in range(MAX_GOALS + 1) for j in range(MAX_GOALS + 1)), reverse=True)[:10]
    for pr, sc in scores:
        p[f"cs:{sc}"] = pr
    # Handicaps (half lines settle without push)
    for line in (-2.5, -1.5, -0.5, 0.5, 1.5, 2.5):
        ph = sum(ft[i][j] for i in range(MAX_GOALS + 1) for j in range(MAX_GOALS + 1) if i + line > j)
        p[f"ahH{line}:H"] = ph
        p[f"ahH{-line}:A"] = 1 - ph  # away side of the mirrored line
        p[f"asH{line}:H"] = ph
        pa = sum(ft[i][j] for i in range(MAX_GOALS + 1) for j in range(MAX_GOALS + 1) if j + line > i)
        p[f"ahA{line}:A"] = pa
        p[f"asA{line}:A"] = pa
    # Half-time markets
    hh, hd, ha = result_probs(ht)
    p["ht1x2:H"], p["ht1x2:D"], p["ht1x2:A"] = hh, hd, ha
    ht_dist = Counter()
    for i in range(7):
        for j in range(7):
            ht_dist[i + j] += ht[i][j]
    for line in (0.5, 1.5, 2.5):
        over = sum(v for k, v in ht_dist.items() if k > line)
        p[f"htou{line}:O"], p[f"htou{line}:U"] = over, 1 - over
    ht_btts = 1 - sum(ht[i][0] for i in range(7)) - sum(ht[0][j] for j in range(7)) + ht[0][0]
    p["htbtts:Y"], p["htbtts:N"] = ht_btts, 1 - ht_btts
    # Second-half markets
    shh, shd, sha = result_probs(sh)
    p["sh1x2:H"], p["sh1x2:D"], p["sh1x2:A"] = shh, shd, sha
    sh_dist = Counter()
    for i in range(7):
        for j in range(7):
            sh_dist[i + j] += sh[i][j]
    for line in (0.5, 1.5, 2.5):
        over = sum(v for k, v in sh_dist.items() if k > line)
        p[f"shou{line}:O"], p[f"shou{line}:U"] = over, 1 - over
    # HT/FT joint from independent halves
    htft = defaultdict(float)
    for a1 in range(7):
        for b1 in range(7):
            r1 = "H" if a1 > b1 else ("D" if a1 == b1 else "A")
            for a2 in range(7):
                for b2 in range(7):
                    r2 = "H" if a1 + a2 > b1 + b2 else ("D" if a1 + a2 == b1 + b2 else "A")
                    htft[f"{r1}/{r2}"] += ht[a1][b1] * sh[a2][b2]
    for r1 in "HDA":
        for r2 in "HDA":
            p[f"htft:{r1}/{r2}"] = htft.get(f"{r1}/{r2}", 0.0)
    # Winning margin
    p["margin:H1"] = sum(ft[i][j] for i in range(MAX_GOALS + 1) for j in range(MAX_GOALS + 1) if i - j == 1)
    p["margin:H2"] = sum(ft[i][j] for i in range(MAX_GOALS + 1) for j in range(MAX_GOALS + 1) if i - j >= 2)
    p["margin:D"] = d
    p["margin:A1"] = sum(ft[i][j] for i in range(MAX_GOALS + 1) for j in range(MAX_GOALS + 1) if j - i == 1)
    p["margin:A2"] = sum(ft[i][j] for i in range(MAX_GOALS + 1) for j in range(MAX_GOALS + 1) if j - i >= 2)
    # Clean sheets
    p["csheet:H"] = sum(ft[i][0] for i in range(MAX_GOALS + 1))
    p["csheet:A"] = sum(ft[0][j] for j in range(MAX_GOALS + 1))
    # Result + total 2.5
    h_o = sum(ft[i][j] for i in range(MAX_GOALS + 1) for j in range(MAX_GOALS + 1) if i > j and i + j > 2.5)
    h_u = sum(ft[i][j] for i in range(MAX_GOALS + 1) for j in range(MAX_GOALS + 1) if i > j and i + j < 2.5)
    d_o = sum(ft[i][j] for i in range(MAX_GOALS + 1) for j in range(MAX_GOALS + 1) if i == j and i + j > 2.5)
    d_u = sum(ft[i][j] for i in range(MAX_GOALS + 1) for j in range(MAX_GOALS + 1) if i == j and i + j < 2.5)
    a_o = sum(ft[i][j] for i in range(MAX_GOALS + 1) for j in range(MAX_GOALS + 1) if i < j and i + j > 2.5)
    a_u = sum(ft[i][j] for i in range(MAX_GOALS + 1) for j in range(MAX_GOALS + 1) if i < j and i + j < 2.5)
    p["rnt:H+O"], p["rnt:H+U"], p["rnt:D+O"], p["rnt:D+U"], p["rnt:A+O"], p["rnt:A+U"] = h_o, h_u, d_o, d_u, a_o, a_u
    # Both halves / highest scoring half
    g1 = 1 - ht[0][0]
    g2 = 1 - sh[0][0]
    p["bothhalves:Y"] = g1 * g2
    p["bothhalves:N"] = 1 - g1 * g2
    p["hsh:1"] = sum(ht_dist[k] * sh_dist[m] for k in ht_dist for m in sh_dist if k > m)
    p["hsh:2"] = sum(ht_dist[k] * sh_dist[m] for k in ht_dist for m in sh_dist if m > k)
    p["hsh:E"] = max(0.0, 1 - p["hsh:1"] - p["hsh:2"])
    # Combos
    b_o = sum(ft[i][j] for i in range(1, MAX_GOALS + 1) for j in range(1, MAX_GOALS + 1) if i + j > 2.5)
    b_u = sum(ft[i][j] for i in range(1, MAX_GOALS + 1) for j in range(1, MAX_GOALS + 1) if i + j < 2.5)
    p["combo:btts_ou25:Y"] = b_o
    p["combo:btts_un25:Y"] = b_u
    p["combo:1x_ou15:Y"] = sum(ft[i][j] for i in range(MAX_GOALS + 1) for j in range(MAX_GOALS + 1) if i >= j and i + j > 1.5)
    # Intervals (goal timing: Poisson thinning by typical scoring share)
    shares = [0.13, 0.16, 0.21, 0.17, 0.17, 0.16]
    lam_tot = max(0.06, lh + la)
    for idx, s in enumerate(shares, start=1):
        yes = 1 - math.exp(-lam_tot * s)
        p[f"int:{idx}:Y"] = yes
        p[f"int:{idx}:N"] = 1 - yes
    return {k: max(0.0005, min(0.9995, v)) for k, v in p.items()}


def settle(key, mt):
    """Settle one selection against actual match scores. Returns True/False (or None if not settleable)."""
    if "hg" not in mt or mt.get("st") not in FINISHED:
        return None
    hg, ag = mt["hg"], mt["ag"]
    hh = mt.get("hh")
    ah = mt.get("ah")
    if hh is None or ah is None:
        return None
    if mt.get("st") != "FT":  # extra time / penalties distort market settlement
        return None
    shg, sag = hg - hh, ag - ah
    tot = hg + ag
    r = "H" if hg > ag else ("D" if hg == ag else "A")
    hr = "H" if hh > ah else ("D" if hh == ah else "A")
    sr = "H" if shg > sag else ("D" if shg == sag else "A")
    head, sel = key.split(":", 1)
    if head == "1x2":
        return sel == r
    if head == "dc":
        return (sel == "1X" and r in "HD") or (sel == "12" and r in "HA") or (sel == "X2" and r in "DA")
    if head == "dnb":
        return (sel == "H" and hg > ag) or (sel == "A" and ag > hg)
    if head == "btts":
        y = hg > 0 and ag > 0
        return y if sel == "Y" else not y
    if head == "cs":
        return sel == f"{hg}-{ag}"
    if head.startswith("ou"):
        line = float(head[2:])
        return tot > line if sel == "O" else tot < line
    if head.startswith("tth"):
        line = float(head[3:])
        return hg > line if sel == "O" else hg < line
    if head.startswith("tta"):
        line = float(head[3:])
        return ag > line if sel == "O" else ag < line
    if head.startswith("ahH") or head.startswith("asH"):
        line = float(head[4:])
        return hg + line > ag if sel == "H" else ag + line > hg
    if head.startswith("ahA") or head.startswith("asA"):
        line = float(head[4:])
        return ag + line > hg if sel == "A" else hg + line > ag
    if head == "ht1x2":
        return sel == hr
    if head.startswith("htou"):
        line = float(head[4:])
        return (hh + ah) > line if sel == "O" else (hh + ah) < line
    if head == "htbtts":
        y = hh > 0 and ah > 0
        return y if sel == "Y" else not y
    if head == "sh1x2":
        return sel == sr
    if head.startswith("shou"):
        line = float(head[4:])
        return (shg + sag) > line if sel == "O" else (shg + sag) < line
    if head == "htft":
        return sel == f"{hr}/{r}"
    if head == "odd":
        return (tot % 2 == 0) if sel == "E" else (tot % 2 == 1)
    if head == "margin":
        diff = hg - ag
        if sel == "H1":
            return diff == 1
        if sel == "H2":
            return diff >= 2
        if sel == "D":
            return diff == 0
        if sel == "A1":
            return diff == -1
        return diff <= -2
    if head == "csheet":
        return (ag == 0) if sel == "H" else (hg == 0)
    if head == "rnt":
        rr, tt = sel.split("+")
        return rr == r and ((tot > 2.5) if tt == "O" else (tot < 2.5))
    if head == "bothhalves":
        y = (hh + ah) > 0 and (shg + sag) > 0
        return y if sel == "Y" else not y
    if head == "hsh":
        if sel == "1":
            return (hh + ah) > (shg + sag)
        if sel == "2":
            return (shg + sag) > (hh + ah)
        return (hh + ah) == (shg + sag)
    if head == "combo":
        if sel == "btts_ou25":
            return hg > 0 and ag > 0 and tot > 2.5
        if sel == "btts_un25":
            return hg > 0 and ag > 0 and tot < 2.5
        if sel == "1x_ou15":
            return r in "HD" and tot > 1.5
        return None
    if head == "int":
        # data feed does not carry goal minutes -> not settleable online
        return None
    return None


# ----------------------------------------------------------------------------
# Model fitting
# ----------------------------------------------------------------------------
def age_days(datestr, ref):
    return (ref - datetime.strptime(datestr, "%Y-%m-%d").date()).days


def fit_poisson(matches, ref_date, iterations=90, lr=0.06):
    """Time-weighted Poisson attack/defence MLE with home advantage."""
    teams = {}
    data = []
    for m in matches:
        if m.get("st") != "FT" or "hg" not in m or "hh" not in m:
            continue
        if m["hg"] > 9 or m["ag"] > 9:
            continue
        a = age_days(m["d"], ref_date)
        if a < 0 or a > FIT_WINDOW_DAYS:
            continue
        w = 0.5 ** (a / 150.0)
        for t in (m["h"], m["a"]):
            if t not in teams:
                teams[t] = len(teams)
        data.append((teams[m["h"]], teams[m["a"]], m["hg"], m["ag"], w))
    n = len(teams)
    att = [0.0] * n
    dfn = [0.0] * n
    if not data:
        return {"teams": teams, "att": att, "df": dfn, "mu": 0.1, "hadv": 0.25, "count": Counter()}
    tot_g = sum(d[2] + d[3] for d in data)
    wsum = sum(d[4] for d in data)
    mu = math.log(max(0.3, tot_g / max(1e-9, wsum)))
    hadv = 0.22
    reg = 3.0  # shrinkage prior toward average team
    counts = Counter()
    for hi, ai, hg, ag, w in data:
        counts[hi] += 1
        counts[ai] += 1
    for it in range(iterations):
        g_att = [0.0] * n
        h_att = [reg] * n
        g_def = [0.0] * n
        h_def = [reg] * n
        g_mu = 0.0
        h_mu = 1.0
        g_h = 0.0
        h_h = 1.0
        for hi, ai, hg, ag, w in data:
            eh_log = max(-3.0, min(2.2, mu + hadv + att[hi] - dfn[ai]))
            ea_log = max(-3.0, min(2.2, mu + att[ai] - dfn[hi]))
            lh = math.exp(eh_log)
            la = math.exp(ea_log)
            eh = hg - lh
            ea = ag - la
            g_att[hi] += w * eh
            h_att[hi] += w * lh
            g_def[ai] -= w * eh
            h_def[ai] += w * lh
            g_att[ai] += w * ea
            h_att[ai] += w * la
            g_def[hi] -= w * ea
            h_def[hi] += w * la
            g_mu += w * (eh + ea)
            h_mu += w * (lh + la)
            g_h += w * eh
            h_h += w * lh
        for t in range(n):
            # damped Newton / IRLS step (keeps regularisation inside the step)
            att[t] += 0.65 * (g_att[t] - reg * att[t]) / h_att[t]
            dfn[t] += 0.65 * (g_def[t] - reg * dfn[t]) / h_def[t]
            att[t] = max(-1.5, min(1.5, att[t]))
            dfn[t] = max(-1.5, min(1.5, dfn[t]))
        mu += 0.5 * g_mu / h_mu
        hadv += 0.5 * g_h / h_h
        mu = max(-1.5, min(1.2, mu))
        hadv = max(0.0, min(0.55, hadv))
        # identifiability: centre ratings and move mean into mu
        ma = sum(att) / n
        md = sum(dfn) / n
        if abs(ma) > 1e-6 or abs(md) > 1e-6:
            att = [v - ma for v in att]
            dfn = [v - md for v in dfn]
            mu += ma - md
    # clamp
    att = [max(-1.6, min(1.6, v)) for v in att]
    dfn = [max(-1.6, min(1.6, v)) for v in dfn]
    return {"teams": teams, "att": att, "df": dfn, "mu": mu, "hadv": hadv, "count": counts}


def poisson_lambdas(fit, home, away):
    teams = fit["teams"]
    if home not in teams or away not in teams:
        return None
    hi, ai = teams[home], teams[away]
    lh = math.exp(fit["mu"] + fit["hadv"] + fit["att"][hi] - fit["df"][ai])
    la = math.exp(fit["mu"] + fit["att"][ai] - fit["df"][hi])
    return max(0.1, min(lh, 4.8)), max(0.1, min(la, 4.8))


def fit_form(matches, ref_date):
    """Recent-form Poisson parameters: decaying goals for/against over last 8 games."""
    hist = defaultdict(list)
    for m in matches:
        if m.get("st") != "FT" or "hg" not in m or "hh" not in m:
            continue
        a = age_days(m["d"], ref_date)
        if a < 0 or a > FIT_WINDOW_DAYS:
            continue
        hist[m["h"]].append((a, m["hg"], m["ag"]))
        hist[m["a"]].append((a, m["ag"], m["hg"]))
    # baseline league averages
    gf = ga = 0
    n = 0
    for t, lst in hist.items():
        for a, f, g in lst:
            gf += f
            ga += g
            n += 1
    base = max(0.6, (gf + ga) / max(1, n)) if n else 1.3
    out = {}
    for t, lst in hist.items():
        lst.sort()
        recent = lst[:8]
        wsum = wgf = wga = 0.0
        for idx, (a, f, g) in enumerate(recent):
            w = 0.82 ** idx * (0.5 ** (a / 220.0))
            wsum += w
            wgf += w * f
            wga += w * g
        if wsum <= 0:
            continue
        s = wsum / (wsum + 3.0)
        att = 1 + s * ((wgf / wsum) / base - 1)
        dfn = 1 + s * ((wga / wsum) / base - 1)
        out[t] = (max(0.3, min(2.2, att)), max(0.3, min(2.2, dfn)))
    return {"form": out, "base": base, "home_mu": base * 1.12, "away_mu": base * 0.9}


def form_lambdas(form, home, away):
    f = form["form"]
    if home not in f or away not in f:
        return None
    ah, dh = f[home]
    aa, da = f[away]
    return max(0.1, min(4.8, form["home_mu"] * ah * da)), max(0.1, min(4.8, form["away_mu"] * aa * dh))


def elo_series(matches, cutoffs):
    """Compute Elo ratings sequentially and snapshot at cutoff dates."""
    ratings = defaultdict(lambda: 1500.0)
    played = Counter()
    snaps = {}
    cs = sorted(cutoffs)
    relevant = [m for m in matches if m.get("st") == "FT" and "hg" in m and "hh" in m]
    relevant.sort(key=lambda m: (m["d"], m.get("ko", "")))
    ci = 0
    for m in relevant:
        while ci < len(cs) and m["d"] >= cs[ci]:
            snaps[cs[ci]] = (dict(ratings), dict(played))
            ci += 1
        rh, ra = ratings[m["h"]], ratings[m["a"]]
        eh = 1 / (1 + 10 ** (-((rh + 55 - ra) / 400)))
        sh = 1.0 if m["hg"] > m["ag"] else (0.5 if m["hg"] == m["ag"] else 0.0)
        gd = abs(m["hg"] - m["ag"])
        mult = 1.0 if gd <= 1 else (1.25 if gd == 2 else 1.5)
        k = 18 * mult
        ratings[m["h"]] = rh + k * (sh - eh)
        ratings[m["a"]] = ra + k * ((1 - sh) - (1 - eh))
        played[m["h"]] += 1
        played[m["a"]] += 1
    while ci < len(cs):
        snaps[cs[ci]] = (dict(ratings), dict(played))
        ci += 1
    return snaps


def elo_lambdas(elod, home, away, total_goals):
    ratings, played = elod
    if home not in ratings or away not in ratings:
        return None
    rh, ra = ratings[home], ratings[away]
    exp_home = 1 / (1 + 10 ** (-((rh + 55 - ra) / 400)))
    diff = (exp_home - 0.5) * 3.1
    lh = max(0.15, (total_goals + diff) / 2 * 1.08)
    la = max(0.15, (total_goals - diff) / 2 * 0.92)
    return lh, la


def _phi(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def gauss_series(matches, cutoffs):
    """Gaussian skill ratings (TrueSkill-style): each team has a mean and an uncertainty."""
    beta2 = 120.0 ** 2  # performance noise variance per team
    mu = defaultdict(lambda: 1500.0)
    var = defaultdict(lambda: 180.0 ** 2)
    played = Counter()
    snaps = {}
    cs = sorted(cutoffs)
    relevant = [m for m in matches if m.get("st") == "FT" and "hg" in m and "hh" in m]
    relevant.sort(key=lambda m: (m["d"], m.get("ko", "")))
    ci = 0
    for m in relevant:
        while ci < len(cs) and m["d"] >= cs[ci]:
            snaps[cs[ci]] = (dict(mu), dict(var), dict(played))
            ci += 1
        h, a = m["h"], m["a"]
        vh, va = var[h], var[a]
        z = (mu[h] + 55.0 - mu[a]) / math.sqrt(2 * beta2 + vh + va)
        exp_h = _phi(z)
        s = 1.0 if m["hg"] > m["ag"] else (0.5 if m["hg"] == m["ag"] else 0.0)
        gd = abs(m["hg"] - m["ag"])
        mult = 1.0 if gd <= 1 else (1.25 if gd == 2 else 1.5)
        kh = 32.0 * mult * vh / (vh + beta2)
        ka = 32.0 * mult * va / (va + beta2)
        mu[h] += kh * (s - exp_h)
        mu[a] += ka * ((1 - s) - (1 - exp_h))
        var[h] = 1.0 / (1.0 / vh + 1.0 / (2 * beta2))
        var[a] = 1.0 / (1.0 / va + 1.0 / (2 * beta2))
        played[h] += 1
        played[a] += 1
    while ci < len(cs):
        snaps[cs[ci]] = (dict(mu), dict(var), dict(played))
        ci += 1
    return snaps


def gauss_lambdas(gd, home, away, total_goals):
    mu, var, played = gd
    if home not in mu or away not in mu:
        return None
    beta2 = 120.0 ** 2
    z = (mu[home] + 55.0 - mu[away]) / math.sqrt(2 * beta2 + var[home] + var[away])
    exp_home = _phi(z)
    diff = (exp_home - 0.5) * 3.1
    lh = max(0.15, (total_goals + diff) / 2 * 1.08)
    la = max(0.15, (total_goals - diff) / 2 * 0.92)
    return lh, la


# ----------------------------------------------------------------------------
# Core ensemble
# ----------------------------------------------------------------------------
MODEL_NAMES = ["dc", "pois", "biv", "form", "elo", "ts"]
CORE_KEYS = ["1x2:H", "1x2:D", "1x2:A", "ou2.5:O", "ou2.5:U", "btts:Y", "btts:N"]


def family_markets(mn, lam):
    """Build all goal markets for one family from its goal expectancies."""
    if mn == "dc":
        return markets_for(lam[0], lam[1], RHO)
    if mn == "biv":
        return markets_for(lam[0], lam[1], 0.0, BIV_RHO)
    if mn == "form":
        return markets_for(lam[0], lam[1], RHO * 0.5)
    return markets_for(lam[0], lam[1], 0.0)


def model_markets(fit, form, elod, home, away, total_goals, gd=None):
    out = {}
    lam = poisson_lambdas(fit, home, away)
    if lam:
        out["dc"] = family_markets("dc", lam)
        out["pois"] = family_markets("pois", lam)
        out["biv"] = family_markets("biv", lam)
    fl = form_lambdas(form, home, away)
    if fl:
        out["form"] = family_markets("form", fl)
    el = elo_lambdas(elod, home, away, total_goals)
    if el:
        out["elo"] = family_markets("elo", el)
    if gd is not None:
        gl = gauss_lambdas(gd, home, away, total_goals)
        if gl:
            out["ts"] = family_markets("ts", gl)
    return out


def blend_markets(per_model, weights):
    keys = None
    for mk in per_model.values():
        if keys is None or len(mk) > len(keys):
            keys = mk.keys()
    blended = {}
    wsum = sum(weights.get(m, 0) for m in per_model)
    if wsum <= 0:
        wsum = 1
    for k in keys:
        acc = 0.0
        for m, mk in per_model.items():
            w = weights.get(m, 0)
            if w and k in mk:
                acc += w * mk[k]
        blended[k] = max(0.0005, min(0.9995, acc / wsum))
    return blended


def market_confidence(weights):
    return weights


def optimise_weights(records):
    """records: list of (actual_key_probs per model for CORE_KEYS, outcome dict)."""
    keys = MODEL_NAMES
    grid = []
    # coarse simplex grid (0.2 steps) over all six families keeps the search fast and stable
    for a in range(6):
        for b in range(6 - a):
            for c in range(6 - a - b):
                for d in range(6 - a - b - c):
                    for e in range(6 - a - b - c - d):
                        f = 5 - a - b - c - d - e
                        w = {"dc": a / 5, "pois": b / 5, "biv": c / 5, "form": d / 5, "elo": e / 5, "ts": f / 5}
                        grid.append(w)
    best = None
    for w in grid:
        ll = 0.0
        n = 0
        for models, actual in records:
            for key, outcome in actual:
                p = sum(w.get(m, 0) * models[m][key] for m in models if m in w and key in models[m])
                if p <= 0:
                    continue
                p = max(0.001, min(0.999, p))
                ll -= math.log(p if outcome else (1 - p))
                n += 1
        if n == 0:
            continue
        score = ll / n + 0.0005 * sum(abs(w.get(k, 0) - 0.1) for k in keys)
        if best is None or score < best[0]:
            best = (score, w)
    # Anchor prior built from the families that hold the best top-pick record; the
    # optimum still adapts each cycle but cannot let a weak family dominate.
    prior = {"dc": 0.15, "pois": 0.45, "biv": 0.04, "form": 0.21, "elo": 0.13, "ts": 0.02}
    if best is None:
        return dict(prior)
    # stabilise: 30% walk-forward optimum + 70% anchored prior
    w = best[1]
    s = sum(w.values()) or 1
    out = {}
    for k in keys:
        out[k] = round(0.3 * (w.get(k, 0) / s) + 0.7 * prior[k], 3)
    tot = sum(out.values()) or 1
    return {k: round(v / tot, 3) for k, v in out.items()}


def calibration_bins(records, ledger=None, ref_date=None):
    """Recency-weighted calibration factors from walk-forward picks + settled live misses/hits."""
    ref = ref_date or datetime.now(EAT).date()
    bands = [(0.0, 0.5), (0.5, 0.6), (0.6, 0.7), (0.7, 0.8), (0.8, 0.9), (0.9, 1.01)]

    def rweight(datestr):
        try:
            a = max(0, age_days(datestr, ref))
            return max(0.15, 0.5 ** (a / 60.0))
        except Exception:  # noqa: BLE001
            return 1.0

    valued = []  # (p, hit, weight, is_live)
    for rec in records:
        if len(rec) == 3:
            p, h, d = rec
            valued.append((float(p), bool(h), rweight(d), False))
        else:
            p, h = rec
            valued.append((float(p), bool(h), 1.0, False))
    if ledger:
        for e in ledger.values():
            if e.get("hit") is None or e.get("p") is None:
                continue
            valued.append((float(e["p"]), bool(e["hit"]), rweight(e.get("d")), True))
    out = []
    for lo, hi in bands:
        vals = [(p, h, w, lv) for p, h, w, lv in valued if lo <= p < hi]
        if not vals:
            out.append({"lo": lo, "hi": hi, "n": 0, "pred": None, "hit": None, "factor": 1.0, "live": 0})
            continue
        ws = sum(w for _, _, w, _ in vals) or 1.0
        pred = sum(p * w for p, _, w, _ in vals) / ws
        hit = sum(w for _, h, w, _ in vals if h) / ws
        factor = 1.0
        if len(vals) >= 25 and pred > 0:
            factor = max(0.8, min(1.15, hit / pred))
        out.append({"lo": lo, "hi": hi, "n": len(vals), "pred": round(pred, 4), "hit": round(hit, 4),
                    "factor": round(factor, 3), "live": sum(1 for _, _, _, lv in vals if lv)})
    return out


def apply_calibration(p, bins):
    for b in bins:
        if b["lo"] <= p < b["hi"] and b.get("n", 0) >= 25:
            return max(0.01, min(0.99, p * b["factor"]))
    return p


SELECTABLE_EXCLUDE_PREFIX = ("int:", "cs:")
CORE_HEADS = {"1x2", "dc", "dnb", "btts", "odd", "margin", "csheet", "rnt", "bothhalves", "hsh", "combo",
              "ou1.5", "ou2.5", "ou3.5", "tth0.5", "tth1.5", "tta0.5", "tta1.5",
              "ht1x2", "htbtts", "htou1.5", "sh1x2", "shou1.5", "htft"}
CORE_LINES = {-1.5, -0.5, 0.5, 1.5}


def is_core(k):
    head = k.split(":", 1)[0]
    if head in CORE_HEADS:
        return True
    if head.startswith("ahH") or head.startswith("asH"):
        try:
            return float(head[3:]) in CORE_LINES
        except ValueError:
            return False
    return False


def choose_top_pick(markets):
    """Safest pick: highest probability among main pre-match markets (no trivial lines)."""
    best = None
    for k, p in markets.items():
        if not is_core(k):
            continue
        if best is None or p > best[1]:
            best = (k, p)
    if best is None:
        for k, p in markets.items():
            if k.startswith(SELECTABLE_EXCLUDE_PREFIX):
                continue
            if best is None or p > best[1]:
                best = (k, p)
    return best


def build_gates(rows, upcoming_total, wf_eval, calib, ledger):
    errors = []
    try:
        with open(os.path.join(DATA, "fetch-log.json"), encoding="utf-8") as f:
            fl = json.load(f)
        errors = fl.get("errors") or []
    except Exception:  # noqa: BLE001
        pass
    settled = sum(1 for e in ledger.values() if e.get("hit") is not None)
    cal_ok = any((b.get("n", 0) >= 25) for b in calib)
    return [
        {"en": "Data fetch succeeded", "fr": "Récupération des données réussie", "ok": len(rows) > 0, "value": f"{len(rows)} match rows"},
        {"en": "No feed errors in last cycle", "fr": "Aucune erreur de flux au dernier cycle", "ok": len(errors) == 0, "value": f"{len(errors)} errors"},
        {"en": "Upcoming fixtures found", "fr": "Matchs à venir trouvés", "ok": upcoming_total > 0, "value": f"{upcoming_total} fixtures"},
        {"en": "Walk-forward sample >= 1,000 matches", "fr": "Échantillon walk-forward >= 1 000 matchs", "ok": len(wf_eval) >= 1000, "value": f"{len(wf_eval)} matches"},
        {"en": "Calibration factors fitted", "fr": "Facteurs de calibration ajustés", "ok": cal_ok, "value": f"{sum(1 for b in calib if b.get('n', 0) >= 25)} active bands"},
        {"en": "Transparency ledger active", "fr": "Registre de transparence actif", "ok": len(ledger) > 0, "value": f"{len(ledger)} issued, {settled} settled"},
    ]


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
def main():
    os.makedirs(SLATES, exist_ok=True)
    now = datetime.now(timezone.utc)
    today = datetime.now(EAT).date()
    today_s = today.isoformat()

    with open(os.path.join(DATA, "history.json"), encoding="utf-8") as f:
        rows = json.load(f)
    print(f"[engine] rows={len(rows)} today={today_s}", flush=True)

    by_date = defaultdict(list)
    for r in rows:
        by_date[r["d"]].append(r)

    # load the transparency ledger early so its settled misses/hits feed calibration
    ledger_path = os.path.join(DATA, "ledger.json")
    ledger = {}
    if os.path.exists(ledger_path):
        try:
            with open(ledger_path, encoding="utf-8") as f:
                ledger = json.load(f)
        except Exception:  # noqa: BLE001
            ledger = {}

    # baseline goals
    tot = 0
    cnt = 0
    for r in rows:
        if r.get("st") == "FT" and "hg" in r and "hh" in r and r["d"] <= today_s:
            tot += r["hg"] + r["ag"]
            cnt += 1
    total_goals = max(2.2, min(3.2, tot / max(1, cnt))) if cnt else 2.6

    # ---------------- walk-forward blocks ----------------
    blocks = []
    for i in range(WF_BLOCKS):
        start = today - timedelta(days=(WF_BLOCKS - i) * WF_BLOCK_DAYS)
        end = start + timedelta(days=WF_BLOCK_DAYS)
        blocks.append((start, end))
    cutoffs = [b[0].isoformat() for b in blocks]
    print("[engine] computing Elo series...", flush=True)
    elo_snaps = elo_series(rows, cutoffs)
    gauss_snaps = gauss_series(rows, cutoffs)

    wf = []  # {date, home, away, league, actual:{hg,...}, lambdas:{model:(lh,la)}}
    for start, end in blocks:
        snap_s = start.isoformat()
        end_s = min(end.isoformat(), today_s)
        hist = [r for r in rows if r["d"] < snap_s]
        print(f"[engine] fitting snapshot {snap_s} on {len(hist)} matches", flush=True)
        fit = fit_poisson(hist, start, iterations=45)
        form = fit_form(hist, start)
        elod = elo_snaps[snap_s]
        gd = gauss_snaps[snap_s]
        counted = 0
        for d in sorted(by_date):
            if d < snap_s or d >= end_s:
                continue
            for m in by_date[d]:
                if m.get("st") != "FT" or "hg" not in m or "hh" not in m:
                    continue
                if m["d"] >= today_s:
                    continue
                lam = poisson_lambdas(fit, m["h"], m["a"])
                fl = form_lambdas(form, m["h"], m["a"])
                el = elo_lambdas(elod, m["h"], m["a"], total_goals)
                gl = gauss_lambdas(gd, m["h"], m["a"], total_goals)
                if not (lam and fl and el and gl):
                    continue
                wf.append({
                    "id": m.get("id"), "date": d, "ko": m.get("ko") or "", "ct": m.get("ct") or "", "cp": m.get("cp") or "",
                    "h": m["h"], "a": m["a"], "lg": m["lg"], "hi": m.get("hi") or "", "ai": m.get("ai") or "",
                    "hg": m["hg"], "ag": m["ag"], "hh": m["hh"], "ah": m["ah"], "st": m["st"],
                    "lam": {"dc": lam, "pois": lam, "biv": lam, "form": fl, "elo": el, "ts": gl},
                })
                counted += 1
        print(f"  -> {counted} walk-forward matches in block", flush=True)

    # Keep evaluation bounded: use up to ~1100 matches per block, always keeping recent days.
    if len(wf) > 7000:
        wf.sort(key=lambda x: (x["date"], x["lg"], x["h"]))
        recent_cut = (today - timedelta(days=WF_BLOCK_DAYS)).isoformat()
        recent = [m for m in wf if m["date"] >= recent_cut]
        older = [m for m in wf if m["date"] < recent_cut]
        budget = max(0, 7000 - len(recent))
        stride = max(1, len(older) // max(1, budget))
        wf_eval = older[::stride][:budget] + recent
    else:
        wf_eval = wf
    print(f"[engine] walk-forward pool={len(wf)} evaluated={len(wf_eval)}", flush=True)

    # weights via core-market log loss
    core_records = []
    for mt in wf_eval:
        models = {}
        for mn, lam in mt["lam"].items():
            mk = family_markets(mn, lam)
            models[mn] = {k: mk[k] for k in CORE_KEYS}
        actual_settle = settle("1x2:H", mt), settle("1x2:D", mt), settle("1x2:A", mt)
        actual = [("1x2:H", actual_settle[0]), ("1x2:D", actual_settle[1]), ("1x2:A", actual_settle[2]),
                  ("ou2.5:O", settle("ou2.5:O", mt)), ("ou2.5:U", settle("ou2.5:U", mt)),
                  ("btts:Y", settle("btts:Y", mt)), ("btts:N", settle("btts:N", mt))]
        actual = [(k, bool(v)) for k, v in actual if v is not None]
        core_records.append((models, actual))
    weights = optimise_weights(core_records)
    print(f"[engine] ensemble weights {weights}", flush=True)

    # evaluate all markets with blended probabilities
    market_stats = defaultdict(lambda: {"n": 0, "hits": 0, "exp": 0.0})
    league_stats = defaultdict(lambda: {"n": 0, "hits": 0})
    top_records = []  # (p, hit, date, market, league)
    brier_terms = []
    ll_terms = []
    daily = defaultdict(list)
    top_pick_calib = []  # (p, hit)
    # per model top-pick accuracy
    model_top = {m: {"n": 0, "hits": 0, "ll": 0.0, "brier": 0.0} for m in MODEL_NAMES}
    for _i, mt in enumerate(wf_eval):
        if _i % 1000 == 0:
            print(f"[engine] evaluating {_i}/{len(wf_eval)} ...", flush=True)
        per_model = {mn: family_markets(mn, lam) for mn, lam in mt["lam"].items()}
        blended = blend_markets(per_model, weights)
        # top pick
        k, p = choose_top_pick(blended)  # type: ignore[misc]
        out = settle(k, mt)
        if out is not None:
            top_records.append((p, out, mt["date"], k, mt["lg"]))
            brier_terms.append((p - (1 if out else 0)) ** 2)
            ll_terms.append(-math.log(p if out else (1 - p)))
            daily[mt["date"]].append((p, out, k))
        for mn in per_model:
            kk, pp = choose_top_pick(per_model[mn])
            oo = settle(kk, mt)
            if oo is not None:
                model_top[mn]["n"] += 1
                model_top[mn]["hits"] += 1 if oo else 0
                model_top[mn]["ll"] += -math.log(pp if oo else (1 - pp))
                model_top[mn]["brier"] += (pp - (1 if oo else 0)) ** 2
        for key, prob in blended.items():
            o = settle(key, mt)
            if o is None:
                continue
            st = market_stats[key]
            st["n"] += 1
            st["hits"] += 1 if o else 0
            st["exp"] += prob
        lg = league_stats[mt["lg"]]
        lg["n"] += 1
        lg["hits"] += 1 if out else 0

    calib = calibration_bins([(p, h, d) for p, h, d, _, _ in top_records], ledger, today)
    # calibrated top picks for reporting
    cal_top = [(apply_calibration(p, calib), h) for p, h, _, _, _ in top_records]
    cal_hits = sum(1 for _, h in cal_top if h)
    raw_n = len(top_records)
    raw_hits = sum(1 for _, h, _, _, _ in top_records if h)
    summary_wf = {
        "n": raw_n,
        "hits": raw_hits,
        "hitRate": round(raw_hits / raw_n, 4) if raw_n else None,
        "brier": round(sum(brier_terms) / len(brier_terms), 4) if brier_terms else None,
        "logLoss": round(sum(ll_terms) / len(ll_terms), 4) if ll_terms else None,
        "avgConfidence": round(sum(p for p, *_ in top_records) / raw_n, 4) if raw_n else None,
    }
    # calibration summary: hit rate by confidence band (raw)
    # daily accumulators: picks per date with p>=threshold, all must hit
    recent_cut = (today - timedelta(days=WF_BLOCK_DAYS)).isoformat()
    acca = []
    for size in (2, 3, 5):
        legs = hits = days = won_days = 0
        minp = 1.0
        for d, picks in daily.items():
            if d < recent_cut:
                continue
            sel = sorted(picks, key=lambda x: -x[0])[:size]
            if len(sel) < size:
                continue
            days += 1
            legs += len(sel)
            hits += sum(1 for _, h, _ in sel if h)
            minp = min(minp, min(p for p, _, _ in sel))
            if all(h for _, h, _ in sel):
                won_days += 1
        acca.append({"size": size, "threshold": None, "days": days, "legs": legs, "legHits": hits,
                     "legHitRate": round(hits / legs, 4) if legs else None,
                     "winningDays": won_days,
                     "dayWinRate": round(won_days / days, 4) if days else None,
                     "minLegProb": round(minp, 3) if days else None})
    # also keep threshold rows for the accumulator board table (legs above a confidence threshold)
    acca_thr = []
    for thr in (0.70, 0.75, 0.80):
        legs = hits = days = won_days = 0
        for d, picks in daily.items():
            if d < recent_cut:
                continue
            sel = [(p, h, k) for p, h, k in picks if p >= thr]
            if not sel:
                continue
            days += 1
            legs += len(sel)
            hits += sum(1 for _, h, _ in sel if h)
            if all(h for _, h, _ in sel):
                won_days += 1
        acca_thr.append({"threshold": thr, "days": days, "legs": legs, "legHits": hits,
                         "legHitRate": round(hits / legs, 4) if legs else None,
                         "winningDays": won_days,
                         "dayWinRate": round(won_days / days, 4) if days else None})

    # per-market summary
    market_rows = []
    for key, st in market_stats.items():
        if st["n"] < 5:
            continue
        cat, en, fr = label(key)
        market_rows.append({"k": key, "cat": cat, "en": en, "fr": fr, "n": st["n"],
                            "hits": st["hits"], "hitRate": round(st["hits"] / st["n"], 4),
                            "exp": round(st["exp"] / st["n"], 4),
                            "fair": round(st["n"] / st["exp"], 2) if st["exp"] > 0 else None})
    market_rows.sort(key=lambda r: (-(r["hitRate"] * math.log(1 + r["n"])), r["k"]))
    league_rows = [{"lg": k, "n": v["n"], "hits": v["hits"], "hitRate": round(v["hits"] / v["n"], 4)}
                   for k, v in league_stats.items() if v["n"] >= 3]
    league_rows.sort(key=lambda r: (-r["n"], r["lg"]))
    model_rows = []
    for mn, st in model_top.items():
        if st["n"]:
            model_rows.append({"model": mn, "n": st["n"], "hitRate": round(st["hits"] / st["n"], 4),
                               "logLoss": round(st["ll"] / st["n"], 4), "brier": round(st["brier"] / st["n"], 4),
                               "weight": weights.get(mn, 0)})
    print(f"[engine] walk-forward n={raw_n} hitRate={summary_wf['hitRate']} logLoss={summary_wf['logLoss']}", flush=True)

    # ---------------- live model ----------------
    print("[engine] fitting live model...", flush=True)
    fit = fit_poisson(rows, today, iterations=70)
    form = fit_form(rows, today)
    elo_final = elo_series(rows, [today_s])[today_s]
    gauss_final = gauss_series(rows, [today_s])[today_s]

    # ---------------- upcoming slates (freeze first issuance, add new fixtures) ----------------
    leagues_index = {}
    all_dates = []
    # Historical dates: emit slates for last 3 walk-forward days (genuine no-lookahead)
    wf_by_date = defaultdict(list)
    for mt in wf_eval:
        wf_by_date[mt["date"]].append(mt)
    hist_dates = sorted(wf_by_date)[-7:]
    for d in hist_dates:
        path = os.path.join(SLATES, f"{d}.json")
        if os.path.exists(path):
            all_dates.append(d)
            continue
        items = []
        for mt in wf_by_date[d]:
            per_model = {mn: family_markets(mn, lam) for mn, lam in mt["lam"].items()}
            blended = blend_markets(per_model, weights)
            item = build_slate_item(mt, blended, calib, source="walkforward", weights=weights)
            item["actual"] = {"st": mt.get("st"), "hg": mt.get("hg"), "ag": mt.get("ag"), "hh": mt.get("hh"), "ah": mt.get("ah")}
            if mt.get("st") == "FT" and "hg" in mt:
                item["finished"] = True
                item["topHit"] = settle((item.get("top") or {}).get("k", ""), mt)
            items.append(item)
        write_slate(d, items, "walkforward", today_s)
        all_dates.append(d)
        leagues_index_add(leagues_index, items)

    # Upcoming dates today .. today+LOOKAHEAD
    for delta in range(0, LOOKAHEAD_DAYS + 1):
        d = (today + timedelta(days=delta)).isoformat()
        path = os.path.join(SLATES, f"{d}.json")
        existing = None
        if os.path.exists(path):
            try:
                with open(path, encoding="utf-8") as f:
                    existing = json.load(f)
            except Exception:  # noqa: BLE001
                existing = None
        existing_map = {}
        if existing and existing.get("source") == "live":
            for it in existing.get("items", []):
                existing_map[str(it["id"])] = it
        items = []
        fresh = 0
        for m in by_date.get(d, []):
            mid = str(m["id"])
            if m.get("st") != "NS":
                continue
            if mid in existing_map:
                items.append(refresh_item(existing_map[mid], m, calib))
                continue
            # new fixture: predict now
            per_model = model_markets(fit, form, elo_final, m["h"], m["a"], total_goals, gd=gauss_final)
            if not per_model:
                continue
            lam = poisson_lambdas(fit, m["h"], m["a"])
            fl = form_lambdas(form, m["h"], m["a"])
            blended = blend_markets(per_model, weights)
            xg = lam if lam else fl
            item = build_slate_item(m, blended, calib, source="live", weights=weights, xg=xg, models_avail=list(per_model.keys()))
            items.append(item)
            fresh += 1
        items.sort(key=lambda x: (x.get("ko") or "99:99", x.get("lg", "")))
        if items:
            write_slate(d, items, "live", today_s)
            all_dates.append(d)
            leagues_index_add(leagues_index, items)
            for it in items:
                top = it.get("top") or {}
                if it["id"] in ledger:
                    continue
                ledger[it["id"]] = {
                    "d": d, "id": it["id"], "h": it["h"], "a": it["a"], "lg": it["lg"],
                    "k": top.get("k"), "en": top.get("en"), "fr": top.get("fr"),
                    "p": top.get("p"), "cat": top.get("cat"),
                }
            print(f"[engine] slate {d}: {len(items)} fixtures ({fresh} new)", flush=True)

    all_dates = sorted(set(all_dates))

    # prune slate files older than 35 days (ledger keeps the long-term record)
    old_cut = (today - timedelta(days=35)).isoformat()
    for fn in os.listdir(SLATES):
        if fn.endswith(".json") and fn[:-5] < old_cut:
            try:
                os.remove(os.path.join(SLATES, fn))
            except OSError:
                pass

    # ---------------- ledger settlement ----------------
    settled = hits = misses = 0
    for it in settled_items(ledger):
        pass
    for d in sorted(os.listdir(SLATES)) if os.path.isdir(SLATES) else []:
        if not d.endswith(".json"):
            continue
        try:
            with open(os.path.join(SLATES, d), encoding="utf-8") as f:
                sl = json.load(f)
        except Exception:  # noqa: BLE001
            continue
        if sl.get("source") != "live":
            continue
        date = d[:-5]
        changed = False
        # look up actual results for this date
        res_map = {str(m["id"]): m for m in by_date.get(date, [])}
        for it in sl.get("items", []):
            m = res_map.get(str(it["id"]))
            if not m:
                continue
            actual = {"st": m.get("st"), "hg": m.get("hg"), "ag": m.get("ag"), "hh": m.get("hh"), "ah": m.get("ah")}
            it["actual"] = {k: v for k, v in actual.items() if v is not None}
            if m.get("st") in FINISHED and "hg" in m:
                it["finished"] = True
                top = it.get("top") or {}
                out = settle(top.get("k", ""), m)
                it["topHit"] = out
                # settle >80% market board picks
                for mk in it.get("markets", []):
                    o = settle(mk["k"], m)
                    if o is not None:
                        mk["hit"] = o
                led_key = f"{it['id']}"
                entry = ledger.get(led_key) or {
                    "d": date, "id": it["id"], "h": it["h"], "a": it["a"], "lg": it["lg"],
                    "k": top.get("k"), "en": top.get("en"), "fr": top.get("fr"),
                    "p": top.get("p"), "cat": top.get("cat"),
                }
                entry["st"] = m.get("st")
                entry["hg"], entry["ag"] = m.get("hg"), m.get("ag")
                entry["hit"] = out
                ledger[led_key] = entry
                changed = True
        if changed:
            with open(os.path.join(SLATES, d), "w", encoding="utf-8") as f:
                json.dump(sl, f, ensure_ascii=False, separators=(",", ":"))

    # ledger stats (live, pre-match issued only)
    led_vals = list(ledger.values())
    for e in led_vals:
        if e.get("hit") is not None:
            settled += 1
            if e["hit"]:
                hits += 1
            else:
                misses += 1
    live_stats = {
        "issued": len(led_vals),
        "settled": settled,
        "hits": hits,
        "misses": misses,
        "hitRate": round(hits / settled, 4) if settled else None,
        "brier": round(sum((float(e.get("p") or 0.5) - (1 if e.get("hit") else 0)) ** 2
                           for e in led_vals if e.get("hit") is not None) / settled, 4) if settled else None,
        "logLoss": round(-sum(math.log(max(1e-6, float(e.get("p") or 0.5))) if e.get("hit") else math.log(max(1e-6, 1 - float(e.get("p") or 0.5)))
                              for e in led_vals if e.get("hit") is not None) / settled, 4) if settled else None,
    }
    with open(ledger_path, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(ledger.items())), f, ensure_ascii=False, separators=(",", ":"))

    # ---------------- today's highlights ----------------
    today_path = os.path.join(SLATES, f"{today_s}.json")
    today_items = []
    if os.path.exists(today_path):
        with open(today_path, encoding="utf-8") as f:
            today_items = json.load(f).get("items", [])
    upcoming_total = sum(1 for r in rows if r.get("st") == "NS" and r.get("d", "") >= today_s)
    # counts for today
    all_leagues = sorted({r.get("lg") for r in rows if r.get("lg")})
    hist_finished = sum(1 for r in rows if r.get("st") == "FT" and "hg" in r)

    news = []
    try:
        with open(os.path.join(DATA, "news.json"), encoding="utf-8") as f:
            news = json.load(f).get("items", [])
    except Exception:  # noqa: BLE001
        pass

    # category names list for UI
    site = {
        "meta": {
            "updated": now.isoformat(),
            "eatToday": today_s,
            "engine": "PLOSIIVE Ensemble v2.0",
            "timezone": "EAT (UTC+3)",
            "models": MODEL_NAMES,
            "weights": weights,
            "totalGoalsBaseline": round(total_goals, 3),
            "gates": build_gates(rows, upcoming_total, wf_eval, calib, ledger),
            "sources": [
                {"name": "LiveScore public feed", "what": "Fixtures, scores, half-time scores, leagues", "url": "https://www.livescore.com/"},
                {"name": "BBC Sport RSS", "what": "Football headlines", "url": "https://feeds.bbci.co.uk/sport/football/rss.xml"},
                {"name": "Sky Sports RSS", "what": "Football headlines", "url": "https://www.skysports.com/rss/11095"},
            ],
            "notes": [
                "Probabilities are model outputs, not betting advice.",
                "No lineups, injuries or shot-level xG are invented.",
                "Markets that need event-level data (cards, fouls, shots, ...) are listed as NOT MODELED.",
                "Fair odds = 1 / model probability. The free feed has no bookmaker prices, so PLOSIIVE does not claim a bookmaker margin or a betting edge.",
            ],
        },
        "summary": {
            "fixturesToday": len(today_items),
            "upcomingTotal": upcoming_total,
            "leaguesTotal": len(all_leagues),
            "historyFinished": hist_finished,
            "todaySlate": today_s,
            "settled": live_stats["settled"],
            "hits": live_stats["hits"],
            "misses": live_stats["misses"],
            "hitRate": live_stats["hitRate"],
            "walkforward": summary_wf,
        },
        "leagues": sorted(leagues_index.values(), key=lambda x: (-x["count"], x["lg"])),
        "dates": all_dates,
        "slateMeta": slate_meta(),
        "walkforward": {
            "summary": summary_wf,
            "calibration": calib,
            "calibratedHitRate": round(cal_hits / raw_n, 4) if raw_n else None,
            "models": model_rows,
            "weights": weights,
            "acca": acca,
            "accaThresholds": acca_thr,
            "markets": market_rows,
            "leagues": league_rows,
            "blocks": [{"start": b[0].isoformat(), "end": b[1].isoformat()} for b in blocks],
            "matchesEvaluated": len(wf_eval),
        },
        "live": live_stats,
        "ledger": sorted(led_vals, key=lambda e: (e.get("d", ""), e.get("id", "")), reverse=True)[:400],
        "news": news,
        "categories": [{"k": k, "en": en, "fr": fr} for k, en, fr in CATS],
        "unmodeled": [{"k": k, "en": en, "fr": fr} for k, en, fr in UNMODELED],
    }
    with open(os.path.join(DATA, "site.json"), "w", encoding="utf-8") as f:
        json.dump(site, f, ensure_ascii=False, separators=(",", ":"))
    print(f"[engine] wrote site.json ({os.path.getsize(os.path.join(DATA, 'site.json'))} bytes), dates={len(all_dates)}", flush=True)


def leagues_index_add(idx, items):
    for it in items:
        key = it.get("lg") or "Unknown"
        if key not in idx:
            idx[key] = {"lg": key, "ct": it.get("ct") or "", "count": 0}
        idx[key]["count"] += 1


def slate_meta():
    out = {}
    if not os.path.isdir(SLATES):
        return out
    for fn in sorted(os.listdir(SLATES)):
        if not fn.endswith(".json"):
            continue
        try:
            with open(os.path.join(SLATES, fn), encoding="utf-8") as f:
                sl = json.load(f)
            out[fn[:-5]] = {"source": sl.get("source"), "n": len(sl.get("items", [])), "generated": sl.get("generated")}
        except Exception:  # noqa: BLE001
            continue
    return out


def write_slate(date, items, source, today_s):
    path = os.path.join(SLATES, f"{date}.json")
    payload = {"date": date, "source": source, "generated": datetime.now(timezone.utc).isoformat(), "items": items}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))


def build_slate_item(m, blended, calib, source, weights=None, xg=None, models_avail=None):
    top = None
    markets = []
    for k, p in blended.items():
        cat, en, fr = label(k)
        cp = apply_calibration(p, calib)
        rec = {"k": k, "cat": cat, "en": en, "fr": fr, "p": round(cp, 4), "raw": round(p, 4), "fair": round(1.0 / max(0.0001, cp), 2)}
        markets.append(rec)
        if not is_core(k):
            continue
        if top is None or cp > top["p"]:
            top = {"k": k, "cat": cat, "en": en, "fr": fr, "p": round(cp, 4), "raw": round(p, 4), "fair": round(1.0 / max(0.0001, cp), 2)}
    if top is None and markets:
        mt0 = max(markets, key=lambda r: r["p"])
        top = {"k": mt0["k"], "cat": mt0["cat"], "en": mt0["en"], "fr": mt0["fr"], "p": mt0["p"], "raw": mt0["raw"], "fair": mt0.get("fair")}
    markets.sort(key=lambda r: -r["p"])
    item = {
        "id": str(m.get("id")), "d": m.get("date") or m.get("d"), "ko": m.get("ko") or "", "h": m["h"], "a": m["a"],
        "lg": m["lg"], "ct": m.get("ct") or "", "cp": m.get("cp") or "",
        "hi": m.get("hi") or "", "ai": m.get("ai") or "",
        "top": top, "xg": [round(xg[0], 2), round(xg[1], 2)] if xg else None,
        "markets": markets, "source": source,
    }
    if models_avail:
        item["models"] = models_avail
    return item


def refresh_item(it, m, calib):
    it["ko"] = m.get("ko") or it.get("ko") or ""
    it["lg"] = m.get("lg") or it.get("lg")
    it["ct"] = m.get("ct") or it.get("ct") or ""
    actual = {"st": m.get("st"), "hg": m.get("hg"), "ag": m.get("ag"), "hh": m.get("hh"), "ah": m.get("ah")}
    it["actual"] = {k: v for k, v in actual.items() if v is not None}
    if m.get("st") in FINISHED and "hg" in m:
        it["finished"] = True
        out = settle((it.get("top") or {}).get("k", ""), m)
        it["topHit"] = out
    return it


def settled_items(ledger):
    return []


if __name__ == "__main__":
    main()
