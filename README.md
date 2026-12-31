# PLOSIIVE — 3D ASCII Match Prediction Engine

Free, automated, bilingual (EN / FR) football pre-match prediction and analytics website.
Live at: **https://abdouroblehdirir-cpu.github.io/plosiive/**

## What it is

PLOSIIVE publishes daily pre-match probabilities for football fixtures across the leagues and competitions found in its free data feed. It works in East Africa Time (EAT, UTC+3) and refreshes itself every 30 minutes through GitHub Actions.

Pages:

- `index.html` — daily summary, safest picks, live football headlines, engine pulse.
- `prediction-center.html` — date picker, league filter, kick-off windows, market board (all modeled goal markets, grouped in categories) and accumulator board.
- `performance.html` — live settled record, walk-forward evaluation, calibration bands, model families, hit rate by market and by league, transparency ledger, validation gates, methodology and disclaimer.

## How it works

1. `scripts/fetch.py` pulls free public data with no API key or fee:
   - LiveScore public JSON feed (fixtures, final scores, half-time scores, leagues)
   - BBC Sport and Sky Sports RSS (headlines)
2. `scripts/engine.py` fits four independent statistical families:
   - Dixon-Coles time-weighted Poisson (attack/defence MLE)
   - Independent Poisson
   - Recent-form Poisson
   - Elo-to-Poisson goal expectancy
3. Ensemble weights are re-optimised on walk-forward log loss every cycle. Six bi-weekly walk-forward blocks (no look-ahead) evaluate top picks, calibration bands, per-market and per-league hit rates, Brier score and Log Loss.
4. Displayed probabilities receive per-band calibration factors learned from the walk-forward errors.
5. Live slates are frozen when a fixture first appears; later cycles add new fixtures and settle results into `data/ledger.json`.
6. GitHub Actions commits the refreshed data and deploys the static site to GitHub Pages.

## Honest limits

- Forecasts are probabilities, not betting advice. A 100% hit rate is mathematically impossible; PLOSIIVE reports its real walk-forward numbers.
- No lineups, injuries, transfers or shot-level xG are invented.
- Goal-derived markets are modeled. Event markets that need free event-level data (cards, fouls, offsides, shots, posts, substitutions, goal kicks, throw-ins, player stats) are shown as **NOT MODELED** until a verified free source exists.

## Local run

```bash
python3 scripts/fetch.py --bootstrap   # build data/history.json
python3 scripts/engine.py              # predictions, walk-forward, ledger
python3 -m http.server 3000            # open http://localhost:3000
```

## One-time GitHub setting

In the repository: **Settings → Pages → Build and deployment → Source: GitHub Actions**. After that the workflow deploys automatically every 30 minutes.

## Files

- `data/site.json` — site snapshot (summary, walk-forward, calibration, ledger, news, gates)
- `data/slates/YYYY-MM-DD.json` — per-day prediction slates
- `data/ledger.json` — frozen pre-match picks with results
- `data/history.json` — compact match database (kept in Actions cache between runs)
- `scripts/fetch.py`, `scripts/engine.py`, `scripts/make_video.py`
- `assets/css/style.css`, `assets/js/app.js`, `assets/video/bg.mp4`
