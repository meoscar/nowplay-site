#!/usr/bin/env python3
"""One pass over data/stations.json: ask each stream which song it is announcing
and append the answers to data/plays/YYYY-MM-DD.jsonl. A sample is one moment,
so "most played" later means "most often caught playing", never a full log."""
import json, pathlib, datetime, sys, concurrent.futures as cf
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from icy import current_title

ROOT = pathlib.Path(__file__).resolve().parent.parent


def one(st):
    try:
        return st["id"], current_title(st["url"])
    except Exception:
        return st["id"], ""


def main():
    stations = json.loads((ROOT / "data" / "stations.json").read_text())
    now = datetime.datetime.now(datetime.timezone.utc)
    with cf.ThreadPoolExecutor(40) as ex:
        res = list(ex.map(one, stations))
    lines = [json.dumps({"t": now.strftime("%Y-%m-%dT%H:%MZ"), "s": i, "title": t}, ensure_ascii=False)
             for i, t in res if t]
    p = ROOT / "data" / "plays" / f"{now:%Y-%m-%d}.jsonl"
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a") as f:
        f.write("\n".join(lines) + ("\n" if lines else ""))
    print(f"{len(lines)} of {len(stations)} stations answered -> {p.name}")


if __name__ == "__main__":
    main()
