"""Build the lighthouse table for Britain, Ireland, Man and the Channel Islands.

Source: Russ Rowlett's Lighthouse Directory (ibiblio.org/lighthouse), one entry
per light. For each entry we keep:
  name, page, tower_year (first year in the entry), established (the
  "Station established YYYY" year if given), first_lit = established or
  tower_year, inactive flag and year, focal_m, range_km, operator, ARLHS id,
  Admiralty id, and coordinates from map links in the entry.
Lights without coordinates in the entry get them from Wikidata by ARLHS id
(P2980) in a later step (src/lights_coords.py).
"""
import html
import re
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "lights"
DER = ROOT / "data" / "derived"
BASE = "https://www.ibiblio.org/lighthouse/"
PAGES = ["irlsw", "irlw", "irle", "nirl", "enge", "engne", "engnw", "engs", "engse",
         "engsw", "engw", "cymn", "cyms", "sctw", "scte", "sctnw", "ork", "sht", "sctse",
         "sctsw", "heb", "ggy", "jey", "iom", "imn", "man"]
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (lighthouse-research, academic)"


def fetch(code):
    p = RAW / f"rowlett_{code}.htm"
    if not p.exists():
        r = S.get(BASE + code + ".htm", timeout=60)
        if r.status_code != 200:
            return None
        p.write_bytes(r.content)
        time.sleep(1)
    return p.read_text(encoding="latin1")


def discover(code, text):
    """Rowlett splits big regions into code.htm, code2.htm ... follow those."""
    extra = set(re.findall(r'href="(' + re.escape(code) + r'\d)\.htm"', text))
    return sorted(extra)


def plain(s):
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def coords(dd_html):
    for rx in [r"cp=(-?\d+\.\d+)~(-?\d+\.\d+)", r"@(-?\d+\.\d+),(-?\d+\.\d+)",
               r"[?&]q=(-?\d+\.\d+),(-?\d+\.\d+)", r"ll=(-?\d+\.\d+),(-?\d+\.\d+)",
               r"lat=(-?\d+\.\d+)&(?:amp;)?lon=(-?\d+\.\d+)"]:
        m = re.search(rx, dd_html)
        if m:
            lat, lon = float(m.group(1)), float(m.group(2))
            if 48 < lat < 62 and -12 < lon < 3:
                return lat, lon
    return None, None


def parse(code, text):
    rows = []
    for m in re.finditer(r"<DT>(.*?)</DT>\s*<DD>(.*?)</DD>", text, re.S | re.I):
        name, dd_html = plain(m.group(1)), m.group(2)
        dd = plain(dd_html)
        if not name or len(name) > 120:
            continue
        yr = re.match(r"(?:ca\.\s*|about\s*)?(1[0-9]\d\d|20[0-2]\d)", dd)
        est = re.search(r"station (?:was )?established (?:in |ca\.\s*|about\s*|around\s*|circa\s*|by\s*)?(1[0-9]\d\d|20[0-2]\d)", dd, re.I)
        inactive = re.search(r"\bInactive\b(?: since (?:ca\.\s*)?(\d{4}))?", dd)
        focal = re.search(r"focal plane (\d+(?:\.\d+)?) m", dd)
        rng = re.search(r"range of (\d+(?:\.\d+)?) km", dd)
        op = re.search(r"(?:Operator|Owner/site manager|Owner): ([^.]+)", dd)
        arlhs = re.search(r"ARLHS ([A-Z]{3}-\d{3,4})", dd)
        adm = re.search(r"Admiralty ([A-Z]\d{4}(?:\.\d+)?)", dd)
        lat, lon = coords(dd_html)
        tower = int(yr.group(1)) if yr else None
        established = int(est.group(1)) if est else None
        first = established or tower
        rows.append(dict(name=name, page=code, tower_year=tower, established=established,
                         first_lit=first, inactive=bool(inactive and inactive.start() < 400),
                         inactive_since=int(inactive.group(1)) if inactive and inactive.group(1) else None,
                         focal_m=float(focal.group(1)) if focal else None,
                         range_km=float(rng.group(1)) if rng else None,
                         operator=op.group(1).strip()[:80] if op else None,
                         arlhs=arlhs.group(1) if arlhs else None,
                         admiralty=adm.group(1) if adm else None,
                         lat=lat, lon=lon, text=dd[:1500]))
    return rows


def main():
    rows, seen = [], set()
    queue = list(PAGES)
    while queue:
        code = queue.pop(0)
        if code in seen:
            continue
        seen.add(code)
        text = fetch(code)
        if text is None:
            print("missing page", code)
            continue
        queue += [c for c in discover(code, text) if c not in seen]
        rows += parse(code, text)
    df = pd.DataFrame(rows)
    df.to_parquet(DER / "lights_rowlett.parquet", index=False)
    print(df.shape, "pages", sorted(seen))
    print("first_lit known", df.first_lit.notna().sum(), "coords", df.lat.notna().sum(),
          "arlhs", df.arlhs.notna().sum(), "established given", df.established.notna().sum())
    print(df.operator.value_counts().head(10))


if __name__ == "__main__":
    main()
