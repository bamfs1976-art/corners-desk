#!/usr/bin/env python3
"""Fetch the market's total-corners prices for upcoming fixtures.

    BZZOIRO_API_KEY=... python3 scripts/fetch_odds.py

Source: Bzzoiro's free API (sports.bzzoiro.com, v2), the CONSENSUS price
across the 2 or 3 bookmakers it reads, lines 7.5 to 11.5. Derived use only:
the site shows a margin-free chance worked out from these prices, never a
bookmaker's name, link or raw price list.

Joins each Bzzoiro event to a fixture in data/corners.js by league and
kick-off time, then by club name. A fixture that does not join exactly
once gets no market price rather than the wrong one.

Writes data/odds.js: const ODDS = {built, fixtures: {fixtureId: {"9.5": {over, under}, ...}}}
With no key set it leaves the existing file alone and exits cleanly, so the
site keeps working without a market column.
"""
import json, os, sys, time, unicodedata, urllib.request, urllib.parse
import datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://sports.bzzoiro.com/api/v2/"
BZ_LEAGUE = {"PL": 1, "LL": 3, "SA": 4}
# Words that say nothing about which club it is.
NOISE = {"fc", "cf", "afc", "ac", "as", "ssc", "us", "sc", "calcio", "de", "del", "club",
         "the", "and", "hove", "albion", "city", "united", "town", "1907", "1909", "1913"}


def get(path, params, key):
    url = API + path + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Authorization": f"Token {key}",
                                               "User-Agent": "corners-desk"})
    for attempt in range(3):
        try:
            return json.load(urllib.request.urlopen(req, timeout=60))
        except Exception as e:  # noqa: BLE001 - network retries
            if attempt == 2:
                raise
            print(f"  retry after {e}")
            time.sleep(3)


def words(name):
    flat = unicodedata.normalize("NFKD", name or "").encode("ascii", "ignore").decode().lower()
    toks = "".join(ch if ch.isalnum() else " " for ch in flat).split()
    return {t for t in toks if t not in NOISE} or set(toks)


def join(events, fixtures, clubs):
    """{fixtureId: eventId}. Same kick-off minute first, then names."""
    out = {}
    for f in fixtures:
        if f.get("tbc"):
            continue
        same = [e for e in events if e["event_date"][:16] == f["d"][:16]]
        hn, an = words(clubs[f["h"]]["name"]), words(clubs[f["a"]]["name"])
        hits = [e for e in same if words(e["home_team"]) & hn and words(e["away_team"]) & an]
        if len(hits) == 1:
            out[f["id"]] = hits[0]["id"]
    return out


def main():
    key = os.environ.get("BZZOIRO_API_KEY", "").strip()
    if not key:
        print("BZZOIRO_API_KEY not set: market prices left as they were.")
        return
    src = (ROOT / "data" / "corners.js").read_text(encoding="utf-8")
    data = json.loads(src[src.index("{"):src.rindex("}") + 1])
    now = dt.datetime.now(dt.timezone.utc)
    result, joined, priced, total = {}, 0, 0, 0
    for code, L in data["leagues"].items():
        up = L["upcoming"]
        total += len(up)
        if not up:
            continue
        events = get("events/", {"league_id": BZ_LEAGUE[code], "date_from": now.date().isoformat(),
                                 "date_to": (now + dt.timedelta(days=9)).date().isoformat(),
                                 "limit": 100}, key)["results"]
        pairs = join(events, up, L["clubs"])
        joined += len(pairs)
        for fid, eid in pairs.items():
            rows = get("odds/", {"event_id": eid, "market": "total_corners", "limit": 50}, key)["results"]
            lines = {}
            for r in rows:
                if r.get("bookmaker_slug") != "consensus" or r.get("line") is None:
                    continue
                # HALF LINES ONLY. A whole line (10.0) can land exactly and
                # return the stake, so its prices do not answer "over or
                # under"; the site prices .5 lines and nothing else.
                if float(r["line"]) % 1 != 0.5:
                    continue
                cell = lines.setdefault(str(float(r["line"])), {})
                if r["outcome"] in ("over", "under") and r.get("decimal_odds"):
                    cell[r["outcome"]] = round(float(r["decimal_odds"]), 3)
                    cell["books"] = max(cell.get("books", 0), int(r.get("bookmaker_count") or 0))
            lines = {k: v for k, v in lines.items() if "over" in v and "under" in v}
            if lines:
                result[str(fid)] = lines
                priced += 1
        print(f"{code}: {len(pairs)} of {len(up)} fixtures joined, "
              f"{sum(1 for f in pairs if str(f) in result)} with corners prices")
    if joined < total // 2:
        sys.exit(f"ERROR: only {joined} of {total} upcoming fixtures joined to Bzzoiro events. "
                 "The names or the kick-off times no longer line up; the old file is kept.")
    (ROOT / "data" / "odds.js").write_text(
        "// Auto-generated by scripts/fetch_odds.py. Do not hand-edit.\n"
        "// Consensus total-corners prices from sports.bzzoiro.com, for derived use only.\n"
        "const ODDS = " + json.dumps({"built": now.strftime("%Y-%m-%dT%H:%MZ"), "fixtures": result},
                                     separators=(",", ":")) + ";\n", encoding="utf-8")
    print(f"odds.js: {priced} fixtures priced")


if __name__ == "__main__":
    main()
