"""Round 4 held-out sample: Wikipedia entries that rounds 1-3 never located
(no linked place with coordinates), placed by matching place names in the
loss sentence against the round-1 gazetteer (places used by the located set).

Rules, fixed before any outcome:
* only entries not in wrecks_located.parquet (matched on page, ship, date);
* the place must follow at/on/near/off/in/upon/onto (optionally "the");
* a name is dropped if more than 20% of all its mentions in the parsed lists
  occur in sentences carrying a foreign marker (country or US state), or if
  it is shorter than 4 letters;
* the sentence itself must carry no foreign marker;
* the name must not run on into a large-area word ("Bristol Channel",
  "Cardigan Bay"); generic names (Black Rock, Holm, Inch...) are dropped;
* when several names match, the first in the sentence wins.
Writes data/derived/wrecks_heldout.parquet with the same columns used by
build_panel.load_wrecks (lat, lon, x, y, year, month, mechanism, loss).
"""
import re
from pathlib import Path

import numpy as np
import pandas as pd

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_panel import project  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DER = ROOT / "data/derived"
FOREIGN = (r"United States|America|Maryland|Virginia|Carolina|Massachusetts|New York|Maine\b|Rhode Island|"
           r"Connecticut|New Jersey|Delaware|Georgia|Florida|Louisiana|Texas|Pennsylvania|Canada|Nova Scotia|"
           r"New Brunswick|Newfoundland|Quebec|Prince Edward Island|Bermuda|Bahamas|Jamaica|West Indies|"
           r"Barbados|Trinidad|Cuba|Mexico|Brazil|Chile|Peru|Argentina|Uruguay|Australia|New Zealand|Tasmania|"
           r"New South Wales|Victoria, |Queensland|India|Ceylon|China|Japan|Africa|Cape Colony|Natal|Egypt|"
           r"France|French|Netherlands|Dutch|Holland|Belgium|Germany|Prussia|Hanover|Denmark|Danish|Norway|"
           r"Sweden|Russia|Finland|Spain|Spanish|Portugal|Italy|Sardinia|Sicily|Malta|Greece|Turkey|Ottoman|"
           r"Gibraltar|Heligoland|Ostend|Dunkirk|Calais|Boulogne|Le Havre|Cherbourg|Brittany|Normandy|"
           r"Alaska|Pacific|Hawaii|California|Oregon|Washington Territory|Great Lakes|Lake [A-Z]")
AREA_WORDS = r"Channel|Bay|Firth|Sound|Estuary|Key|Lough|Strait|Roads"


def key(d):
    return d.page + "|" + d.ship.astype(str) + "|" + d.year.astype(str) + "|" + d.month.astype(str) + "|" + d.day.astype(str)


def main():
    w = pd.read_parquet(DER / "wp_wrecks_parsed.parquet")
    w = w[w.year.between(1750, 1913)].copy()
    L = pd.read_parquet(DER / "wrecks_located.parquet")
    places = L.groupby("place").agg(lat=("lat", "first"), lon=("lon", "first")).reset_index()
    places["name"] = places.place.str.replace(r",.*", "", regex=True).str.replace(r" \(.*\)", "", regex=True)
    places = places[places.name.str.len() >= 4].drop_duplicates("name")
    generic = r"(?:The )?(?:Black|White|Red|Long|Inch|Holm|Main|South|North|Green|Rock|Ness|Knock|Point|Head|Bank|Sand|Sands|Skerry|Skerries)(?: Rock| Rocks| Island| Head| Point| Bank)?"
    places = places[~places.name.str.fullmatch(generic)]
    foreign = w.loss.str.contains(FOREIGN, regex=True)
    names = sorted(places.name, key=len, reverse=True)
    rx = re.compile(r"\b(?:at|on|near|off|in|upon|onto) (?:the )?(" + "|".join(re.escape(n) for n in names)
                    + r")\b(?! (?:" + AREA_WORDS + r")\b)")
    hit_all = w.loss.str.extract(rx)[0]
    share = foreign.groupby(hit_all).mean()
    bad = set(share[share > 0.2].index)
    un = w[~key(w).isin(set(key(L)))].copy()
    un = un[~un.loss.str.contains(FOREIGN, regex=True)]
    un["place"] = un.loss.str.extract(rx)[0]
    un = un[un.place.notna() & ~un.place.isin(bad)]
    un = un.merge(places[["name", "lat", "lon"]].rename(columns={"name": "place"}), on="place", how="left")
    un["x"], un["y"] = project(un.lat.values, un.lon.values)
    un.to_parquet(DER / "wrecks_heldout.parquet")
    print(len(w), "unlocated kept", len(un), "names dropped as ambiguous", len(bad))
    print(un.mechanism.value_counts().to_dict())
    print(sorted(bad)[:60])


if __name__ == "__main__":
    main()
