#!/usr/bin/env python3
"""Take one day's snapshot of the open Radio Browser directory.

Radio Browser is an open, community database that exists to be queried; its
`clickcount` is picks in the last 24 hours and `clicktrend` is that count
minus the 24 hours before it. Keeping one snapshot a day is what turns those
two numbers into a trend line over months. Only the most-picked stations are
kept (not the whole directory), and nothing here comes from the phones.

    python3 tools/snapshot.py          # writes data/history/YYYY-MM-DD.json
"""
import json, sys, time, urllib.request, datetime, pathlib

HOSTS = ["https://de1.api.radio-browser.info", "https://nl1.api.radio-browser.info",
         "https://at1.api.radio-browser.info"]
UA = "NowplayWeb/0.1 (open-data trend snapshot)"
KEEP = 300
FIELDS = ("stationuuid", "name", "countrycode", "country", "tags", "language",
          "codec", "bitrate", "clickcount", "clicktrend", "homepage")


def get(path):
    last = None
    for host in HOSTS:
        try:
            req = urllib.request.Request(host + path, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception as e:  # try the next mirror
            last = e
            time.sleep(1)
    raise SystemExit(f"Radio Browser unreachable: {last}")


def main():
    rows = get(f"/json/stations/search?order=clickcount&reverse=true&limit={KEEP}&hidebroken=true")
    out = [{k: r.get(k) for k in FIELDS} for r in rows]
    day = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    p = pathlib.Path(__file__).resolve().parent.parent / "data" / "history" / f"{day}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"day": day, "stations": out}, ensure_ascii=False, separators=(",", ":")))
    print(f"wrote {p} ({len(out)} stations)")


if __name__ == "__main__":
    main()
