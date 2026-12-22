"""Read the song title a radio stream is announcing right now (ICY metadata)."""
import re, urllib.request


def current_title(url, timeout=12):
    """One title, or '' when the stream announces none. Reads one metadata block (~16 KB)."""
    req = urllib.request.Request(url, headers={"Icy-MetaData": "1", "User-Agent": "Mozilla/5.0 (NowplayWeb sampler)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        m = int(r.headers.get("icy-metaint", "0") or 0)
        if not m:
            return ""
        r.read(m)
        n = r.read(1)[0] * 16
        if not n:
            return ""
        t = r.read(n).decode("utf8", "replace").strip("\x00")
        mm = re.search(r"StreamTitle='(.*?)';", t)
        return (mm.group(1) if mm else t).strip()
