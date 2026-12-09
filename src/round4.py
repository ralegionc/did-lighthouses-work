"""Round 4 (PREREGISTRATION_ROUND4.md): D1-D3, G1-G4, S1-S2.
Writes results/round4.json."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyfixest as pf
from scipy import stats
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_panel import AT_SEA, DER, WIN, YEAR_MAX, YEAR_MIN, load_sites, stacks  # noqa: E402
from exploratory import DRIVEN, NAVIG  # noqa: E402
from round3 import night_hours  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BINS = ["short", "mid", "long"]
R = 10


def prep(df):
    df = df[df.year.between(YEAR_MIN, YEAR_MAX) & df.month.notna()].copy()
    df["mech"] = np.where(df.mechanism == "stranding", "strand", np.where(df.mechanism.isin(AT_SEA), "at_sea", None))
    df = df[df.mech.notna()]
    drv = df.loss.str.contains(DRIVEN, case=False)
    nav = df.loss.str.contains(NAVIG, case=False)
    df["kind"] = np.where(df.mech == "at_sea", "at_sea",
                          np.where(drv, "driven", np.where(nav, "navigational", "other_strand")))
    nh = night_hours(df.lat.values, df.month.values)
    df["bin"] = np.where(nh < 10, "short", np.where(nh >= 14, "long", "mid"))
    return df.reset_index(drop=True)


def panel(S, W, shift=0):
    tree = cKDTree(W[["x", "y"]].values)
    rows = []
    for s in S.itertuples():
        idx = tree.query_ball_point([s.x, s.y], R * 1000)
        if idx:
            c = W.iloc[idx].groupby(["year", "bin"]).size().rename("n").reset_index()
            c["site"] = s.site
            rows.append(c)
    C = pd.concat(rows).set_index(["site", "year", "bin"]).n
    parts = []
    for sid, tsite, T, ctrl in stacks(S, R, shift=shift):
        years = [y for y in range(T - WIN, T + WIN + 1) if y != T and YEAR_MIN <= y <= YEAR_MAX]
        idx = pd.MultiIndex.from_product([[tsite] + list(ctrl), years, BINS], names=["site", "year", "bin"])
        df = pd.DataFrame(index=idx).reset_index()
        df["n"] = C.reindex(idx).fillna(0).values
        df["stack"] = sid
        df["tp"] = ((df.site == tsite) & (df.year > T)).astype(int)
        df["treated_n"] = np.where(df.site == tsite, df.n, 0)
        parts.append(df)
    P = pd.concat(parts, ignore_index=True)
    for b in BINS:
        P[f"tp_{b}"] = P.tp * (P.bin == b)
    return P


def model(P):
    return pf.fepois("n ~ tp_short + tp_mid + tp_long | stack^site^bin + stack^year^bin", data=P,
                     vcov={"CRV1": "site"})


def comb(m, w):
    b = m.coef()
    names = list(b.index)
    v = np.array([w.get(n, 0.0) for n in names])
    est, se = float(v @ b.values), float(np.sqrt(v @ m._vcov @ v))
    return dict(irr=float(np.exp(est)), lo=float(np.exp(est - 1.96 * se)), hi=float(np.exp(est + 1.96 * se)),
                p=float(2 * stats.norm.sf(abs(est / se))))


def effects(P):
    m = model(P)
    return dict(short=comb(m, {"tp_short": 1}), mid=comb(m, {"tp_mid": 1}), long=comb(m, {"tp_long": 1}),
                long_vs_short=comb(m, {"tp_long": 1, "tp_short": -1}),
                treated_events=int(P.treated_n.sum()) // 1, stacks=int(P["stack"].nunique()))


def main():
    S = load_sites()
    H = prep(pd.read_parquet(DER / "wrecks_heldout.parquet"))
    out = {"heldout_counts": H.groupby(["kind", "bin"]).size().rename("n").reset_index().to_dict("records")}
    nav = H[H.kind == "navigational"]
    Pn = panel(S, nav)
    # treated_n double counts a site's wrecks once per stack it is treated in: one stack per site
    e = effects(Pn)
    out["D1"] = e["long_vs_short"] | dict(verdict="pass" if e["long_vs_short"]["lo"] > 1 else "fail")
    out["D2"] = e["short"] | dict(verdict="pass" if e["short"]["irr"] <= 0.75 and e["short"]["hi"] < 1 else "fail")
    out["D3"] = e["long"] | dict(verdict="pass" if e["long"]["hi"] < 1 else "fail")
    out["navigational_all_bins"] = e
    g4n = int(Pn.treated_n.sum())
    out["G4"] = dict(treated_navigational=g4n, verdict="pass" if g4n >= 150 else "fail (underpowered)")
    g1 = effects(panel(S, H[H.kind == "driven"]))
    out["G1"] = g1["short"] | dict(all_bins=g1, verdict="pass" if g1["short"]["hi"] >= 1 else "fail")
    g2 = effects(panel(S, H[H.kind == "at_sea"]))
    out["G2"] = g2["short"] | dict(all_bins=g2, verdict="pass" if g2["short"]["hi"] >= 1 else "fail")
    g3 = effects(panel(S, nav, shift=-20))
    out["G3"] = dict(D1=g3["long_vs_short"], D2=g3["short"],
                     verdict="fail" if g3["long_vs_short"]["lo"] > 1 or g3["short"]["hi"] < 1 else "pass")
    # secondary
    Lc = prep(pd.read_parquet(DER / "wrecks_located.parquet"))
    pooled = pd.concat([Lc, H], ignore_index=True)
    s1 = effects(panel(S, pooled[pooled.kind == "navigational"]))
    out["S1"] = dict(D1=s1["long_vs_short"], D2=s1["short"], long=s1["long"])
    tall = S.focal_m >= 30
    s2 = {}
    for lab, mask in (("focal_30m_plus", tall), ("focal_under_30m", ~tall & S.focal_m.notna())):
        Ps = panel(S, Lc[Lc.kind == "navigational"])
        treated_sites = set(S.site[mask])
        keep = Ps.groupby("stack").apply(lambda d: d.loc[d.tp == 1, "site"].isin(treated_sites).any()
                                         if (d.tp == 1).any() else False)
        Ps = Ps[Ps["stack"].isin(keep[keep].index)]
        s2[lab] = effects(Ps)["short"] | dict(stacks=int(Ps["stack"].nunique()))
    out["S2"] = s2
    for k in ("D1", "D2", "D3", "G1", "G2", "G3", "G4", "S1", "S2"):
        v = out[k]
        print(k, json.dumps({a: b for a, b in v.items() if a != "all_bins"}, default=float)[:500], flush=True)
    print("nav bins", json.dumps(out["navigational_all_bins"], default=float)[:600])
    (ROOT / "results" / "round4.json").write_text(json.dumps(out, indent=2, default=float))


if __name__ == "__main__":
    main()
