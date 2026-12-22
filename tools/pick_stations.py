#!/usr/bin/env python3
"""Choose the stations to listen to: popular music stations of the open Radio
Browser directory, per genre tag, keeping only those that announce song titles.
Writes data/stations.json (uuid, name, country, tags, stream). Run by hand now and then."""
import json, pathlib, urllib.request, concurrent.futures as cf, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from icy import current_title

H = "https://de1.api.radio-browser.info/json"
TAGS = ["pop", "rock", "oldies", "jazz", "hits", "80s", "90s", "70s", "60s", "50s", "classic rock", "country",
        "blues", "soul", "r&b", "hip hop", "dance", "electronic", "latin", "reggae", "metal", "classical",
        "j-pop", "k-pop", "c-pop", "mandopop", "anime", "city pop", "enka", "folk", "schlager", "christmas"]
PER_TAG = 14


def get(u):
    req = urllib.request.Request(u, headers={"User-Agent": "NowplayWeb/0.1 (station picker)"})
    return json.load(urllib.request.urlopen(req, timeout=60))


def probe(r):
    try:
        return r if current_title(r["url_resolved"] or r["url"]) else None
    except Exception:
        return None


def main():
    cand = {}
    for tag in TAGS:
        q = tag.replace(" ", "%20").replace("&", "%26")
        for r in get(f"{H}/stations/search?tag={q}&tagExact=true&order=clickcount&reverse=true&limit={PER_TAG*2}&hidebroken=true&is_https=false"):
            cand.setdefault(r["stationuuid"], r)
    cand = list(cand.values())
    with cf.ThreadPoolExecutor(40) as ex:
        ok = [r for r in ex.map(probe, cand) if r]
    out = [{"id": r["stationuuid"], "name": r["name"].strip(), "cc": r["countrycode"], "tags": r["tags"],
            "url": r["url_resolved"] or r["url"]} for r in ok]
    p = pathlib.Path(__file__).resolve().parent.parent / "data" / "stations.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=0))
    print(f"{len(cand)} candidates, {len(out)} announce titles -> {p}")


if __name__ == "__main__":
    main()
