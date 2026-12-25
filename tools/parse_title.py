"""Turn the raw text a station announces into (artist, title), or None.

Stations announce all sorts of things: "Artist - Title", "Title - ARTIST",
`ARTIST~TITLE~~1999~~385~...`, `Artist - text="Title" song_spot="M" ...`,
jingles, adverts, the station's own name. None means "not a song we can use";
it is better to drop a line than to count a station slogan as an artist.
"""
import re

_AD = re.compile(r"advert|advertisement|jingle|commercial|\bspot\b|werbung|publicit|pubblicit|join today|"
                 r"donate|www\.|https?://|\.com\b|\.org\b|\.fm\b|news|nachrichten|weather|wetter|traffic|"
                 r"station id|stationid|sweeper|promo", re.I)
_TEXT = re.compile(r'^(?P<artist>.*?)\s*-\s*text="(?P<title>[^"]+)"')
_PREFIX = re.compile(r"^(?:[^:\-~]{2,30}\s::\s|/\s+)")
_SPLIT_CREDIT = re.compile(r"\s*(?:,|\bfeat\.?|\bfeaturing\b|\bft\.?|\bwith\b| / | x | vs\.? )\s+", re.I)


def split_raw(raw):
    """(left, right, sep) halves of one line, before deciding which is the artist."""
    t = (raw or "").strip()
    if not t or len(t) < 3 or len(t) > 160:
        return None
    m = _TEXT.match(t)
    if m:
        return m["artist"].strip(), m["title"].strip(), "text"
    if "~" in t:
        p = t.split("~")
        if len(p) >= 2 and p[0].strip() and p[1].strip():
            return p[0].strip(), p[1].strip(), "tilde"
        return None
    t = _PREFIX.sub("", t).strip()
    if _AD.search(t):
        return None
    parts = re.split(r"\s+[-–—]\s+", t)
    if len(parts) == 2 and all(p.strip() for p in parts):
        return parts[0].strip(), parts[1].strip(), "dash"
    if len(parts) > 2:  # "Artist - Title - Remix": the first two are the pair
        return parts[0].strip(), " - ".join(parts[1:]).strip(), "dash"
    return None


_NOT_ARTIST = {"traditional", "trad", "various", "various artists", "unknown", "n/a", "anonymous", "va", "unbekannt",
               "artist", "unknown artist", "airtime", "title", "music", "radio"}
# Sponsors, adverts and tags a station puts where an artist goes.
_NOT_NAME = re.compile(r"^adwtag|^unknown\b|^\d{4}\b|^\d+$|廣告|广告|有限公司|建設|建设|工作室|電台|电台|\bfilm festival\b|\bgiornate\b", re.I)


def squash(x):
    return re.sub(r"[\W_]+", "", x.casefold())


def names_station(side, station):
    """True when one side of a line is just the station's own name."""
    a, b = squash(side), squash(station)
    return len(b) >= 4 and len(a) >= 3 and (a in b or b in a)


def artists_of(name):
    """The credited artists of one side, lower-cased keys with a display form."""
    out = []
    name = re.sub(r"\(\s*(?=feat|ft)", ", ", name, flags=re.I).replace("(", " ").replace(")", " ")
    for a in _SPLIT_CREDIT.split(name):
        a = re.sub(r"\s+", " ", a).strip(" '\"`.")
        if 2 <= len(a) <= 60 and not _AD.search(a) and a.casefold() not in _NOT_ARTIST and not _NOT_NAME.search(a):
            out.append(a)
    return out


def display(name, seen):
    """Most common spelling; ALL CAPS only if nothing else was seen."""
    best = max(seen, key=lambda s: (s != s.upper(), seen[s]))
    return best if best != best.upper() or len(best) <= 4 else best.title()


def orientation(raws):
    """For one station: is the artist on the left of the dash? Artists come back
    again and again, titles much less, so the side that repeats more is the artist."""
    from collections import Counter
    left, right = Counter(), Counter()
    for r in raws:
        s = split_raw(r)
        if s and s[2] == "dash":
            left[s[0].casefold()] += 1
            right[s[1].casefold()] += 1
    rl = sum(c - 1 for c in left.values())
    rr = sum(c - 1 for c in right.values())
    return "right" if rr > rl + 1 else "left"


def stuck_titles(raws, min_samples=12, share=0.5):
    """Titles a station announces in at least half of its samples (and at least
    `min_samples` of them): a station that repeats one line all day is
    announcing its own name or a jingle, not playing one song 24 times a day."""
    from collections import Counter
    c = Counter(r.strip() for r in raws)
    n = len(raws)
    return {t for t, k in c.items() if k >= min_samples and k >= share * n}
