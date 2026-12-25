#!/usr/bin/env python3
"""Read data/plays/*.jsonl and write data/derived/artists.json:
per station its most-caught artists, and per artist the stations, countries
and genre tags it was caught on. These are samples of "what was playing at
that moment", so shares are rough and small counts are noise."""
import json, pathlib, glob, collections, datetime, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from parse_title import split_raw, artists_of, orientation, display, names_station, stuck_titles

ROOT = pathlib.Path(__file__).resolve().parent.parent
LOOP = 15


def main():
    stations = {s["id"]: s for s in json.loads((ROOT / "data" / "stations.json").read_text())}
    raws = collections.defaultdict(list)
    n = 0
    for f in sorted(glob.glob(str(ROOT / "data" / "plays" / "*.jsonl"))):
        for line in open(f):
            r = json.loads(line)
            if r["s"] in stations:
                raws[r["s"]].append(r["title"])
                n += 1
    per_station = {}
    spell = collections.defaultdict(collections.Counter)
    songs_seen = collections.defaultdict(set)
    for sid, rs in raws.items():
        stuck = stuck_titles(rs)
        rs = [r for r in rs if r.strip() not in stuck]
        side = orientation(rs)
        c = collections.Counter()
        here = collections.defaultdict(set)
        for raw in rs:
            s = split_raw(raw)
            if not s:
                continue
            a, t, kind = s
            if kind == "dash" and side == "right":
                a, t = t, a
            if names_station(a, stations[sid]["name"]) or names_station(t, stations[sid]["name"]):
                continue
            for who in artists_of(a)[:2]:
                k = who.casefold()
                c[k] += 1
                spell[k][who] += 1
                songs_seen[k].add(t.casefold())
                here[k].add(t.casefold())
        # one song caught 15+ times at one station is a looped stream, not a rotation
        for k in [k for k, n in c.items() if n >= LOOP and len(here[k]) == 1]:
            del c[k]
        per_station[sid] = c
    names = {k: display(k, sp) for k, sp in spell.items()}
    artists = collections.defaultdict(lambda: {"n": 0, "stations": {}})
    for sid, c in per_station.items():
        for k, cnt in c.items():
            artists[k]["n"] += cnt
            artists[k]["stations"][sid] = cnt
    out = {
        "updated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "samples": n,
        "stations": {sid: {"name": stations[sid]["name"], "cc": stations[sid]["cc"], "tags": stations[sid]["tags"],
                           "top": [[names[k], v] for k, v in c.most_common(12)]}
                     for sid, c in per_station.items() if c},
        "artists": {names[k]: {"n": v["n"], "songs": len(songs_seen[k]), "stations": v["stations"]}
                    for k, v in sorted(artists.items(), key=lambda kv: -kv[1]["n"])[:1500]},
    }
    p = ROOT / "data" / "derived" / "artists.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    print(f"{n} samples, {len(out['artists'])} artists, {len(out['stations'])} stations -> {p}")


if __name__ == "__main__":
    main()
