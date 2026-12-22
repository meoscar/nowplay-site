# data

`history/YYYY-MM-DD.json`: the 300 most-picked stations of the open
[Radio Browser](https://www.radio-browser.info/) directory on that day, with
`clickcount` (picks in the last 24 hours) and `clicktrend` (that minus the 24
hours before). Taken once a day by `.github/workflows/snapshot.yml`.
Radio Browser's data is open; this is a short chart list, not the directory.
