"""Light sites, wreck classes and the stacked event-study panel.

Definitions follow PREREGISTRATION.md.
  site   : lights within 2 km of each other merged; first_lit = earliest.
  mech   : stranding vs at_sea (foundered, collision, fire, missing);
           wrecked_unspecified and other are dropped.
  stack  : one per treated site s with T_s in [1765, 1898]; window T-15..T+15,
           event year 0 dropped. Controls are sites first lit after T+15 that
           are more than 2R from s, and neither s nor a control may have
           another site within R first lit inside the window.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
DER = ROOT / "data" / "derived"
CRS_FROM, CRS_TO = 4326, 3035
YEAR_MIN, YEAR_MAX = 1750, 1913
T_MIN, T_MAX = 1765, 1898
WIN = 15
AT_SEA = {"foundered", "collision", "fire", "missing"}
WINTER = {10, 11, 12, 1, 2, 3}


def project(lat, lon):
    from pyproj import Transformer
    tr = Transformer.from_crs(CRS_FROM, CRS_TO, always_xy=True)
    x, y = tr.transform(np.asarray(lon), np.asarray(lat))
    return np.asarray(x), np.asarray(y)


def load_sites(merge_km=2.0):
    L = pd.read_parquet(DER / "lights.parquet")
    L = L[L.first_lit.notna() & L.lat.notna()]
    L = L[~L.name.str.contains("Lightship|Lightvessel|Light Vessel|General Sources", case=False)]
    L = L[L.first_lit <= 1913].copy()
    L["x"], L["y"] = project(L.lat, L.lon)
    L = L.sort_values("first_lit").reset_index(drop=True)
    tree = cKDTree(L[["x", "y"]].values)
    parent = list(range(len(L)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, j in tree.query_pairs(merge_km * 1000):
        a, b = find(i), find(j)
        if a != b:
            parent[max(a, b)] = min(a, b)  # sorted by first_lit, so min index is earliest
    L["site"] = [find(i) for i in range(len(L))]
    S = L.loc[L.index.isin(L.site)].copy()  # root rows are the earliest lights
    S["n_lights"] = L.groupby("site").size().reindex(S.site).values
    S["names"] = L.groupby("site").name.apply(lambda s: " / ".join(s)).reindex(S.site).values
    return S[["site", "name", "names", "n_lights", "first_lit", "lat", "lon", "x", "y", "page",
              "focal_m", "text"]].reset_index(drop=True)


def load_wrecks():
    W = pd.read_parquet(DER / "wrecks_located.parquet")
    W = W[W.year.between(YEAR_MIN, YEAR_MAX)].copy()
    W["mech"] = np.where(W.mechanism == "stranding", "strand",
                         np.where(W.mechanism.isin(AT_SEA), "at_sea", None))
    W = W[W.mech.notna()].copy()
    W["season"] = np.where(W.month.isin(WINTER), "winter", np.where(W.month.notna(), "summer", None))
    return W.reset_index(drop=True)


def ring_counts(S, W, r_in_km, r_out_km, by_season=False):
    """Counts of wrecks per site-year-mech (and season) within the ring."""
    tree = cKDTree(W[["x", "y"]].values)
    rows = []
    keys = ["year", "mech"] + (["season"] if by_season else [])
    for s in S.itertuples():
        idx = tree.query_ball_point([s.x, s.y], r_out_km * 1000)
        if not idx:
            continue
        sub = W.iloc[idx]
        d = np.hypot(sub.x - s.x, sub.y - s.y) / 1000
        sub = sub[(d >= r_in_km) & (d < r_out_km)]
        if by_season:
            sub = sub[sub.season.notna()]
        if len(sub):
            c = sub.groupby(keys).size().rename("n").reset_index()
            c["site"] = s.site
            rows.append(c)
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame(columns=keys + ["n", "site"])


def stacks(S, R_km, t_min=T_MIN, t_max=T_MAX, shift=0):
    """List of (stack_id, treated site, T, control sites). `shift` moves the
    treated site's date by `shift` years (placebo dates); the window and the
    eligibility rules then use the shifted date."""
    xy = S[["x", "y"]].values
    tree = cKDTree(xy)
    first = S.first_lit.values
    out = []
    for i, s in S.iterrows():
        T = int(s.first_lit) + shift
        if not (t_min <= T <= t_max):
            continue
        lo, hi = T - WIN, T + WIN
        near = [j for j in tree.query_ball_point(xy[i], R_km * 1000) if j != i]
        if any(lo <= first[j] <= hi for j in near):
            continue
        if shift and any(lo <= first[j] <= hi for j in near + [i]):
            continue  # placebo windows must not contain a real lighting
        ctrl = []
        for j in np.where(first > hi)[0]:
            if np.hypot(*(xy[j] - xy[i])) <= 2 * R_km * 1000:
                continue
            nj = [k for k in tree.query_ball_point(xy[j], R_km * 1000) if k != j]
            if any(lo <= first[k] <= hi for k in nj):
                continue
            ctrl.append(S.site[j])
        if ctrl:
            out.append((len(out), s.site, T, ctrl))
    return out


def stacked_panel(S, W, R_in, R_out, R_excl, shift=0, by_season=False, t_max=T_MAX):
    C = ring_counts(S, W, R_in, R_out, by_season=by_season)
    keys = ["site", "year", "mech"] + (["season"] if by_season else [])
    C = C.set_index(keys).n
    mechs = ["strand", "at_sea"]
    seasons = ["winter", "summer"] if by_season else [None]
    parts = []
    for sid, tsite, T, ctrl in stacks(S, R_excl, shift=shift, t_max=t_max):
        years = [y for y in range(T - WIN, T + WIN + 1) if y != T and YEAR_MIN <= y <= YEAR_MAX]
        sites = [tsite] + list(ctrl)
        idx = pd.MultiIndex.from_product([sites, years, mechs] + ([seasons] if by_season else []),
                                         names=keys)
        df = pd.DataFrame(index=idx).reset_index()
        df["n"] = C.reindex(idx).fillna(0).values
        df["stack"] = sid
        df["treated"] = (df.site == tsite).astype(int)
        df["T"] = T
        df["e"] = df.year - T
        df["post"] = (df.e > 0).astype(int)
        parts.append(df)
    P = pd.concat(parts, ignore_index=True)
    P["strand"] = (P.mech == "strand").astype(int)
    P["tp"] = P.treated * P.post
    P["tp_strand"] = P.tp * P.strand
    return P
