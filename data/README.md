# data

`history/YYYY-MM-DD.json`: the 300 most-picked stations of the open
[Radio Browser](https://www.radio-browser.info/) directory on that day, with
`clickcount` (picks in the last 24 hours) and `clicktrend` (that minus the 24
hours before). Taken once a day by `.github/workflows/snapshot.yml`.
Radio Browser's data is open; this is a short chart list, not the directory.

`stations.json`: ~240 popular music stations from the same directory that
announce song titles (chosen by `tools/pick_stations.py`). `plays/YYYY-MM-DD.jsonl`:
what each was announcing at the moment of an hourly sample
(`.github/workflows/sample-titles.yml`). Samples, not a full play log.

`derived/artists.json`: rebuilt after every sample by `tools/aggregate.py`
(`tools/parse_title.py` splits "Artist - Title" and friends and drops adverts
and station slogans; `python3 tools/test_parse.py` runs its tests). Per
station its most-caught artists; per artist the stations it was caught on.
