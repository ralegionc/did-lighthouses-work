"""Give each parsed wreck a point location from the place links in its loss
sentence, and keep those on the coasts of Britain, Ireland and the Channel
Islands.

Rule (fixed before any outcome was looked at):
  * walk the links in the loss sentence in order;
  * take the first that has primary coordinates and is not a large area:
    type country/state/adm1st/adm2nd/adm3rd, or dim > 30 km, or a sea/ocean/
    channel/firth/bay whose dim is unknown are skipped (they name a region,
    not a spot);
  * links to ships (their articles carry the ship's own wreck site) and to
    big islands or island groups (Channel Islands, Hebrides, Orkney,
    Shetland, Isle of Wight, Anglesey, Isle of Man, Skye, Mull, Islay, Lewis,
    Arran, Jura, Achill), counties and rivers are skipped too; added 2026-12-07 after
    a dry run on partial coordinates showed them, before any outcome;
  * keep the wreck if that point is inside the study box, within 10 km of
    the Natural Earth 1:10m land boundary, and its nearest country is the
    UK, Ireland, the Isle of Man, Guernsey or Jersey (drops France).
Also records the preposition before the place ("off", "at", "on", "near").

Output: data/derived/wrecks_located.parquet
"""
import re
import zipfile
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import box

ROOT = Path(__file__).resolve().parents[1]
DER = ROOT / "data" / "derived"
RAW = ROOT / "data" / "raw"
BOX = (-11.5, 49.0, 2.6, 61.5)  # lon_min, lat_min, lon_max, lat_max
CRS = 3035  # ETRS89 LAEA Europe, metres
COAST_KM = 10.0
AREA_TYPES = {"country", "state", "adm1st", "adm2nd", "adm3rd", "region"}
SHIP_RE = re.compile(r"^(HMS|HMY|HMT|HMSV|HMHS|HMRC|SS|CSS|USS|USRC|RMS|PS|TS|SV|MV|SMS|HNLMS|FS) |"
                     r"\((\d{4} )?ship\)|steamship\)|\(lightvessel\)|\(ship\)")
REGION_RE = re.compile(r"^(Channel Islands|(Outer |Inner )?Hebrides|Orkney( Islands)?|Shetland( Islands)?|"
                       r"Isle of Wight|Anglesey|Isle of Man|(Isle of )?Skye|(Isle of )?Mull|Islay|"
                       r"(Isle of )?Lewis|Lewis and Harris|(Isle of )?Arran|Jura|Achill Island|"
                       r"Mainland, (Orkney|Shetland)|Wales|Scotland|England|Ireland|Great Britain|"
                       r"United Kingdom|County [A-Z].*|.*shire|Cornwall|Devon|Kent|Norfolk|Suffolk|Essex|"
                       r"Sussex|Northumberland|Cumberland|Dorset|Durham|Fife|Caithness|Sutherland|River .+|.+ River|Humber|Thames Estuary|Severn Estuary|Solent|Bristol Channel|Firth of .+|.+ Firth|Morecambe Bay|The Wash)$")
KEEP_COUNTRIES = {"GBR", "IRL", "IMN", "GGY", "JEY"}
SEA_WORDS = re.compile(r"\b(Sea|Ocean|Channel|Firth|Bay|Sound|Strait|Minch|Approaches|Estuary)\b")


def coastline():
    zf = RAW / "coast" / "ne_10m_land.zip"
    land = gpd.read_file(f"zip://{zf}")
    land = land.clip(box(BOX[0] - 1, BOX[1] - 1, BOX[2] + 1, BOX[3] + 1)).to_crs(CRS)
    return land.boundary.union_all(), land.union_all()


def pick(links, coords):
    for t in links:
        c = coords.get(t)
        if c is None or np.isnan(c["lat"]):
            continue
        title = c["resolved"] if isinstance(c["resolved"], str) else t
        if SHIP_RE.search(title) or REGION_RE.match(title) or REGION_RE.match(t):
            continue
        typ = c["type"].lower() if isinstance(c["type"], str) else ""
        dim = c["dim"]
        if typ in AREA_TYPES:
            continue
        if dim is not None and not np.isnan(dim) and dim > 30000:
            continue
        if SEA_WORDS.search(c["resolved"] if isinstance(c["resolved"], str) else t) and (dim is None or np.isnan(dim)):
            continue
        return t, c
    return None, None


def preposition(loss, target):
    m = re.search(r"\b(off|at|on|near|upon|in|into|onto|outside|from)\s+(?:the\s+)?" + re.escape(target.split(",")[0].split(" (")[0]),
                  loss, re.I)
    return m.group(1).lower() if m else None


def main():
    w = pd.read_parquet(DER / "wp_wrecks_parsed.parquet")
    lc = pd.read_parquet(DER / "link_coords.parquet")
    lc["dim"] = pd.to_numeric(lc["dim"], errors="coerce")
    coords = {r.target: dict(lat=r.lat, lon=r.lon, type=r.type, dim=r.dim, resolved=r.resolved)
              for r in lc.itertuples()}
    picked = [pick(ls.split("|") if ls else [], coords) for ls in w.links]
    w["place"] = [p[0] for p in picked]
    w["lat"] = [p[1]["lat"] if p[1] else np.nan for p in picked]
    w["lon"] = [p[1]["lon"] if p[1] else np.nan for p in picked]
    w["place_type"] = [p[1]["type"] if p[1] else None for p in picked]
    print("wrecks", len(w), "with a point", w.lat.notna().sum())
    inbox = w.lon.between(BOX[0], BOX[2]) & w.lat.between(BOX[1], BOX[3])
    w = w[inbox].copy()
    print("inside box", len(w))
    g = gpd.GeoDataFrame(w, geometry=gpd.points_from_xy(w.lon, w.lat), crs=4326).to_crs(CRS)
    coast, land = coastline()
    g["coast_km"] = g.geometry.distance(coast) / 1000
    g["on_land"] = g.geometry.within(land)
    g = g[g.coast_km <= COAST_KM].copy()
    ctry = gpd.read_file(f"zip://{RAW / 'coast' / 'ne_10m_admin_0_countries.zip'}")[["ADM0_A3", "geometry"]]
    ctry = ctry.clip(box(BOX[0] - 1, BOX[1] - 1, BOX[2] + 1, BOX[3] + 1)).to_crs(CRS)
    near = gpd.sjoin_nearest(g[["geometry"]], ctry, how="left")
    near = near[~near.index.duplicated()]
    g["country"] = near.ADM0_A3.reindex(g.index).values
    print("nearest country:", g.country.value_counts().head(8).to_dict())
    g = g[g.country.isin(KEEP_COUNTRIES)].copy()
    g["x"], g["y"] = g.geometry.x, g.geometry.y
    g["prep"] = [preposition(l, p) for l, p in zip(g.loss, g.place)]
    out = pd.DataFrame(g.drop(columns="geometry"))
    out.to_parquet(DER / "wrecks_located.parquet", index=False)
    print("within %.0f km of coast: %d" % (COAST_KM, len(out)))
    print(out.mechanism.value_counts())
    print(out.groupby(out.year // 25 * 25).size())
    print(out.place.value_counts().head(25))


if __name__ == "__main__":
    main()
