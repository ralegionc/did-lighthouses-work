"""K3: distance between the Wikipedia-derived wreck point and the coordinates
in Ireland's Wreck Inventory for the same wreck (same normalised name, same
date). Writes results/K3.json and data/derived/k3_matches.csv."""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DER = ROOT / "data" / "derived"
RES = ROOT / "results"
RES.mkdir(exist_ok=True)


def norm(s):
    s = re.sub(r"\(.*?\)", " ", str(s)).lower()
    s = re.sub(r"[^a-z ]", " ", s)
    s = re.sub(r"\b(the|hms|ss|ps|hmy)\b", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def hav(lat1, lon1, lat2, lon2):
    p = np.radians
    a = np.sin(p(lat2 - lat1) / 2) ** 2 + np.cos(p(lat1)) * np.cos(p(lat2)) * np.sin(p(lon2 - lon1) / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(a))


def main():
    ir = pd.read_csv(ROOT / "data/raw/ireland/wiid.csv", encoding="utf-8-sig", low_memory=False)
    ir.columns = [c.strip() for c in ir.columns]
    ir = ir[(ir.DD_Lat != 0) & ir.DD_Lat.notna()].copy()
    ir["date"] = pd.to_datetime(ir["Date of Loss"], format="%d/%m/%Y", errors="coerce")
    ir = ir[ir.date.notna()]
    ir["key"] = ir["Wreck Name"].map(norm)
    w = pd.read_parquet(DER / "wrecks_located.parquet")
    w = w[w.day.notna() & w.month.notna()].copy()
    w["date"] = pd.to_datetime(dict(year=w.year, month=w.month, day=w.day), errors="coerce")
    w["key"] = w.ship.map(norm)
    m = w.merge(ir[["key", "date", "DD_Lat", "DD_Long", "Place of Loss", "Source of Co-ordinate"]],
                on=["key", "date"])
    m["km"] = hav(m.lat, m.lon, m.DD_Lat, m.DD_Long)
    m[["ship", "date", "loss", "place", "lat", "lon", "DD_Lat", "DD_Long", "Place of Loss",
       "Source of Co-ordinate", "km"]].to_csv(DER / "k3_matches.csv", index=False)
    q = m.km.quantile([0.25, 0.5, 0.75, 0.9]).to_dict()
    res = dict(n=len(m), quantiles_km={str(k): float(v) for k, v in q.items()},
               verdict="pass" if q[0.5] <= 10 else "fail")
    (RES / "K3.json").write_text(json.dumps(res, indent=2))
    print(res)


if __name__ == "__main__":
    main()
