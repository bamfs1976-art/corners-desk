#!/usr/bin/env python3
"""Build data/corners.js from Bookings Desk's published files.

    python3 scripts/build_data.py            # fetch from bookingsdesk.netlify.app
    python3 scripts/build_data.py --from DIR  # read the same files from a local folder

Bookings Desk already harvests every fixture and its per-side corners
(data/*_fixtures.js, data/*_fxstats.js) and each club's name and crest
(the CLUBS list in data/*_data.js). This site reads those rather than
running a second harvest, so there is one data feed to pay for and keep
right.

Writes one file the pages load:

    const CORNERS = {built, leagues: {PL: {name, season, clubs: {code: {name, img}},
                     played: [[date, home, away, hc, ac], ...],
                     upcoming: [{id, d, r, h, a, tbc}, ...]}}}
"""
import argparse, datetime as dt, json, re, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = "https://bookingsdesk.netlify.app/data/"
LEAGUES = {
    "PL": ("Premier League", "pl"),
    "LL": ("La Liga", "laliga"),
    "SA": ("Serie A", "seriea"),
}
FINISHED = {"FT", "AET", "PEN"}
DAYS_AHEAD = 8


def fetch(name, local):
    if local:
        return (Path(local) / name).read_text(encoding="utf-8")
    req = urllib.request.Request(SOURCE + name, headers={"User-Agent": "corners-desk-build"})
    return urllib.request.urlopen(req, timeout=60).read().decode("utf-8")


def json_object(src, label):
    i, j = src.find("{"), src.rfind("}")
    if i < 0 or j < 0:
        sys.exit(f"ERROR: {label} has no object in it")
    return json.loads(src[i:j + 1])


FIX_RE = re.compile(r'\{id:(\d+),d:"([^"]*)",r:(\d+),h:"(\w+)",a:"(\w+)"(?:,ref:(?:"[^"]*"|null))?,st:"(\w*)"')
CLUB_RE = re.compile(r'\{short:"(\w+)",name:"([^"]+)",img:"([^"]*)"')


def fixtures(src, label):
    rows = [dict(id=int(m[0]), d=m[1], r=int(m[2]), h=m[3], a=m[4], st=m[5]) for m in FIX_RE.findall(src)]
    declared = re.search(r"(\d+) fixtures", src)
    if not rows or (declared and int(declared.group(1)) != len(rows)):
        sys.exit(f"ERROR: {label}: read {len(rows)} fixtures, the header says "
                 f"{declared.group(1) if declared else '?'}. The file's shape has changed.")
    return rows


def tbc_times(fx):
    """A round with five or more fixtures at one timestamp is a placeholder
    calendar, not real kick-offs (the same rule Bookings Desk uses)."""
    count = {}
    for f in fx:
        count[(f["r"], f["d"])] = count.get((f["r"], f["d"]), 0) + 1
    return {k for k, n in count.items() if n >= 5}


def build(local, now):
    out = {"built": now.strftime("%Y-%m-%dT%H:%MZ"), "source": "Bookings Desk harvest (API-Football)",
           "leagues": {}}
    for code, (name, pre) in LEAGUES.items():
        fx = fixtures(fetch(f"{pre}_fixtures.js", local), f"{pre}_fixtures.js")
        st = json_object(fetch(f"{pre}_fxstats.js", local), f"{pre}_fxstats.js")
        clubs = {m[0]: {"name": m[1], "img": m[2]} for m in CLUB_RE.findall(fetch(f"{pre}_data.js", local))}
        codes = {f["h"] for f in fx} | {f["a"] for f in fx}
        missing = sorted(c for c in codes if c not in clubs)
        if missing:
            sys.exit(f"ERROR: {code}: no club name for {missing}")
        played, upcoming = [], []
        tbc = tbc_times(fx)
        horizon = (now + dt.timedelta(days=DAYS_AHEAD)).isoformat()
        recent = (now - dt.timedelta(hours=3)).isoformat()
        for f in sorted(fx, key=lambda f: (f["d"], f["id"])):
            s = st.get(str(f["id"])) or {}
            hc = (s.get(f["h"]) or {}).get("corners")
            ac = (s.get(f["a"]) or {}).get("corners")
            if f["st"] in FINISHED:
                if hc is not None and ac is not None:
                    played.append([f["d"][:10], f["h"], f["a"], int(hc), int(ac)])
            elif recent <= f["d"] <= horizon:
                upcoming.append({"id": f["id"], "d": f["d"], "r": f["r"], "h": f["h"], "a": f["a"],
                                 "tbc": (f["r"], f["d"]) in tbc})
        used = {c for r in played for c in r[1:3]} | {c for u in upcoming for c in (u["h"], u["a"])}
        season = re.search(r"(\d{4}-\d{2})", fetch(f"{pre}_fixtures.js", local)[:400])
        out["leagues"][code] = {"name": name, "season": season.group(1) if season else None,
                                "clubs": {c: clubs[c] for c in sorted(used)},
                                "played": played, "upcoming": upcoming}
        print(f"{code}: {len(played)} played with corners, {len(upcoming)} upcoming in {DAYS_AHEAD} days")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--from", dest="local", help="read the Bookings Desk files from this folder")
    ap.add_argument("--now", help="ISO time to build as (tests)")
    a = ap.parse_args()
    now = dt.datetime.fromisoformat(a.now) if a.now else dt.datetime.now(dt.timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=dt.timezone.utc)
    data = build(a.local, now)
    (ROOT / "data" / "corners.js").write_text(
        "// Auto-generated by scripts/build_data.py. Do not hand-edit.\n"
        f"// Built {data['built']} from Bookings Desk's published fixture and corner files.\n"
        "const CORNERS = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8")


if __name__ == "__main__":
    main()
