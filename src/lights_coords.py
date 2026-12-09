"""Fill lighthouse coordinates from Wikidata by ARLHS id (P2980), then by
English Wikipedia article linked in the Rowlett entry text is not available, so
fall back to Wikidata label match within the UK/Ireland box.

Writes data/derived/lights.parquet with a coord_source column.
"""
import json
import re
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
DER = ROOT / "data" / "derived"
RAW = ROOT / "data" / "raw" / "lights"
H = {"Accept": "application/sparql-results+json", "User-Agent": "lighthouse-research/0.1"}


def sparql(q):
    r = requests.get("https://query.wikidata.org/sparql", params={"query": q}, headers=H, timeout=120)
    r.raise_for_status()
    return r.json()["results"]["bindings"]


def point(s):
    lon, lat = map(float, re.match(r"Point\(([-\d.eE]+) ([-\d.eE]+)\)", s).groups())
    return lat, lon


def main():
    df = pd.read_parquet(DER / "lights_rowlett.parquet")
    cache = RAW / "wikidata_arlhs.json"
    if not cache.exists():
        b = sparql("""SELECT ?item ?arlhs ?coord ?label WHERE {
            ?item wdt:P2980 ?arlhs ; wdt:P625 ?coord .
            FILTER(STRSTARTS(?arlhs, "ENG") || STRSTARTS(?arlhs, "SCO") || STRSTARTS(?arlhs, "WAL")
                   || STRSTARTS(?arlhs, "IRE") || STRSTARTS(?arlhs, "NIR") || STRSTARTS(?arlhs, "CHI")
                   || STRSTARTS(?arlhs, "NTI") || STRSTARTS(?arlhs, "IOM") || STRSTARTS(?arlhs, "GUE") || STRSTARTS(?arlhs, "JER"))
            OPTIONAL { ?item rdfs:label ?label FILTER(lang(?label)="en") } }""")
        cache.write_text(json.dumps(b))
    b = json.loads(cache.read_text())
    wd = {}
    for x in b:
        wd.setdefault(x["arlhs"]["value"].replace("-", "").replace(" ", ""), point(x["coord"]["value"]))
    print("wikidata ARLHS ids with coords:", len(wd))
    df["coord_source"] = df.lat.notna().map({True: "rowlett_maplink", False: None})
    for i, r in df[df.lat.isna() & df.arlhs.notna()].iterrows():
        if r.arlhs.replace("-", "") in wd:
            df.loc[i, ["lat", "lon"]] = wd[r.arlhs.replace("-", "")]
            df.loc[i, "coord_source"] = "wikidata_arlhs"
    # sanity: Rowlett map link vs Wikidata where both exist
    both = df[(df.coord_source == "rowlett_maplink") & df.arlhs.fillna("").str.replace("-", "").isin(wd)]
    if len(both):
        import numpy as np
        d = [np.hypot((r.lat - wd[r.arlhs.replace("-", "")][0]) * 111, (r.lon - wd[r.arlhs.replace("-", "")][1]) * 111 * np.cos(np.radians(r.lat)))
             for r in both.itertuples()]
        print("map link vs wikidata distance km: median %.2f, 90th %.2f, n %d"
              % (np.median(d), np.percentile(d, 90), len(d)))
    df.to_parquet(DER / "lights.parquet", index=False)
    print(df.coord_source.value_counts(dropna=False))
    print("usable (coords + first_lit):", (df.lat.notna() & df.first_lit.notna()).sum())


if __name__ == "__main__":
    main()
