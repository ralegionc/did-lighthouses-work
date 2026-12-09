"""Lifeboat station opening years and positions (Wikipedia), for round 3 controls.
Writes data/derived/lifeboats.parquet: station, opened, lat, lon."""
import json
import re
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/controls"
API = "https://en.wikipedia.org/w/api.php"
UA = {"User-Agent": "did-lighthouses-work research script"}


def wikitext(title):
    r = requests.get(API, params=dict(action="parse", page=title, prop="wikitext", format="json",
                                      formatversion=2, redirects=1), headers=UA, timeout=60)
    return r.json()["parse"]["wikitext"]


def titles_from_lists():
    out = set()
    for page in ["List of RNLI stations", "List of former RNLI stations"]:
        f = RAW / (page.replace(" ", "_") + ".wiki")
        if not f.exists():
            f.write_text(wikitext(page), encoding="utf-8")
        t = f.read_text(encoding="utf-8")
        out |= {m.strip() + " Lifeboat Station" for m in re.findall(r"\{\{Lbs\|([^}|]+)", t)}
        out |= {m.strip() for m in re.findall(r"\[\[([^\]|#]+Lifeboat Station)", t)}
    return sorted(out)


def batch(titles):
    rows = []
    for i in range(0, len(titles), 50):
        chunk = titles[i:i + 50]
        r = requests.post(API, data=dict(action="query", titles="|".join(chunk), prop="revisions|coordinates",
                                          rvprop="content", rvslots="main", colimit="max", redirects=1,
                                          format="json", formatversion=2), headers=UA, timeout=120).json()
        for p in r["query"]["pages"]:
            if p.get("missing"):
                continue
            txt = p["revisions"][0]["slots"]["main"]["content"] if p.get("revisions") else ""
            c = (p.get("coordinates") or [{}])[0]
            rows.append(dict(station=p["title"], lat=c.get("lat"), lon=c.get("lon"), text=txt))
        time.sleep(1)
    return rows


def opened(txt):
    m = re.search(r"\|\s*(?:opened|established|founded|built)\s*=\s*([^\n]+)", txt, re.I)
    s = m.group(1) if m else ""
    y = re.findall(r"\b(1[6-9]\d\d|20[0-2]\d)\b", s)
    if y:
        return int(y[0]), "infobox"
    m = re.search(r"(?:established|opened|founded|first lifeboat)[^.]{0,80}?\b(1[6-9]\d\d)\b", txt, re.I)
    return (int(m.group(1)), "text") if m else (None, None)


def main():
    titles = titles_from_lists()
    rows = batch(titles)
    (RAW / "lifeboat_pages.json").write_text(json.dumps(rows), encoding="utf-8")
    df = pd.DataFrame(rows)
    df[["opened", "opened_src"]] = df.text.apply(lambda t: pd.Series(opened(t)))
    df = df.drop(columns="text")
    df.to_parquet(ROOT / "data/derived/lifeboats.parquet")
    print(len(titles), len(df), df.opened.notna().sum(), df.lat.notna().sum(),
          ((df.opened <= 1898) & df.lat.notna()).sum())


if __name__ == "__main__":
    main()
