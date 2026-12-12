# Corners Desk

Corners won and conceded, and tested over/under chances, for the Premier League,
La Liga and Serie A. Sister site to Bookings Desk. 18+ research, not betting advice.

Live: https://cornersdesk.netlify.app

## Rules (same as Bookings Desk)

- Every number shown comes from `assets/core.js`, and `tests/test-core.mjs` checks those
  functions reproduce the backtest exactly.
- 18+ framing on every page. No bet slips, bookmaker or affiliate links, or accounts.
- Works signed out on mobile.

## Pages

- `index.html`: this week's matches. Expected corners each side, chances on 8.5 to 11.5 total
  corners, the market's chance where Bzzoiro has a price, and which side should win more corners.
- `accas.html`: weekend accas for over 8.5, 9.5 and 10.5 total corners, 6 to 10 legs. Legs are the
  weekend's matches (Friday to Sunday, UK time, not yet kicked off) with the highest model chance,
  one per match. Shows the combined chance,
  the market's where every leg has a price, and how the same acca did in the backtest.
- `club.html`: corner tables per league, and each club's matches.
- `method.html`: how it works, the test results (read from `research/result.json`), limits.

## Logo and icons

`brand/kit/` holds the logo files, web icons and the usage guide (`brand/kit/GUIDELINES.md`).
`brand/build/` holds the scripts that draw them. The site uses `assets/logo.svg`, `assets/logo-dark.svg`
and the icons in the site root.

## Data

- `scripts/build_data.py` reads Bookings Desk's published fixtures, per-match corners and club
  names (`bookingsdesk.netlify.app/data/`) and writes `data/corners.js`.
- `scripts/fetch_odds.py` reads consensus total-corners prices from Bzzoiro (needs the
  `BZZOIRO_API_KEY` repository secret) and writes `data/odds.js`. Without the key it skips.
- `.github/workflows/data.yml` runs both twice a day, checks, and commits.

## The model and its test

`python3 research/backtest.py` (add `--write` to refresh `research/result.json`).
Each side's expected corners = league home or away average × own corners won × opponent's
corners conceded, shrunk towards the league (K = 30 games). Totals use a negative binomial
(r = 60). Tuned on 2018/19 to 2022/23, tested on 2,967 unseen matches (2023/24 to 2025/26):
Brier 0.2281 → 0.2255 on lines 8.5 to 11.5, better than the league average in all three leagues.
`research/record.json` comes from football-data.co.uk via the DataHub mirror (PDDL).

## Checks

```
python3 research/backtest.py
node tests/test-core.mjs
node scripts/check-site.mjs
```
