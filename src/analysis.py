"""Pre-registered round 1: H1-H4, K0, K1, K2, K4. (K3 in check_locations.py,
K5 in check_labels.py.) Writes results/round1.json."""
import json
import re
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import pyfixest as pf
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_panel import load_sites, load_wrecks, stacked_panel, DER  # noqa: E402

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
RES.mkdir(exist_ok=True)
FE = "stack^site^mech + stack^year^mech"
R = 10


def fit(P, rhs="tp + tp_strand", fe=FE):
    return pf.fepois(f"n ~ {rhs} | {fe}", data=P, vcov={"CRV1": "site"})


def eff(m, name):
    b, se = float(m.coef()[name]), float(m.se()[name])
    return dict(coef=b, se=se, irr=float(np.exp(b)), lo=float(np.exp(b - 1.96 * se)),
                hi=float(np.exp(b + 1.96 * se)), p=float(2 * stats.norm.sf(abs(b / se))))


def main_models(S, W, out):
    P = stacked_panel(S, W, 0, R, R)
    out["panel"] = dict(rows=len(P), stacks=int(P["stack"].nunique()), sites=int(P.site.nunique()),
                        wrecks_in_treated=int(P[P.treated == 1].n.sum()))
    m = fit(P)
    out["H1"] = eff(m, "tp_strand")
    out["H4"] = eff(m, "tp")
    h1 = out["H1"]
    out["H1"]["verdict"] = ("pass" if h1["hi"] < 1 and h1["irr"] <= 0.85 else
                            "real but small" if h1["hi"] < 1 else "fail")
    out["H4"]["verdict"] = "pass" if out["H4"]["lo"] <= 1 <= out["H4"]["hi"] else "fail"
    # strandings alone (DiD, not DDD), for reading
    m2 = fit(P[P.strand == 1], rhs="tp", fe="stack^site + stack^year")
    out["strandings_only_DiD"] = eff(m2, "tp")
    return P


def event_study(P, out):
    bins = {"m15": (-15, -11), "m10": (-10, -6), "p1": (1, 5), "p6": (6, 10), "p11": (11, 15)}
    Q = P.copy()
    rhs = []
    for k, (a, b) in bins.items():
        Q[f"tb_{k}"] = Q.treated * Q.e.between(a, b)
        Q[f"tbs_{k}"] = Q[f"tb_{k}"] * Q.strand
        rhs += [f"tb_{k}", f"tbs_{k}"]
    m = fit(Q, rhs=" + ".join(rhs))
    coefs = {k: eff(m, f"tbs_{k}") for k in bins}
    names = list(m.coef().index)
    idx = [names.index("tbs_m15"), names.index("tbs_m10")]
    b = m.coef().values[idx]
    V = np.asarray(m._vcov)[np.ix_(idx, idx)]
    wald = float(b @ np.linalg.solve(V, b))
    p = float(stats.chi2.sf(wald, 2))
    big = max(abs(coefs["m15"]["coef"]), abs(coefs["m10"]["coef"]))
    out["K1"] = dict(bins=coefs, wald_p=p, max_abs_lead=big,
                     verdict="pass" if p >= 0.05 and big <= 0.2 else "fail")
    out["event_atsea"] = {k: eff(m, f"tb_{k}") for k in bins}


def seasons(S, W, out):
    P = stacked_panel(S, W, 0, R, R, by_season=True)
    P["win"] = (P.season == "winter").astype(int)
    P["tp_strand_w"] = P.tp_strand * P.win
    P["tp_strand_s"] = P.tp_strand * (1 - P.win)
    P["tp_w"] = P.tp * P.win
    P["tp_s"] = P.tp * (1 - P.win)
    fe = "stack^site^mech^season + stack^year^mech^season"
    m = fit(P, rhs="tp_w + tp_s + tp_strand_w + tp_strand_s", fe=fe)
    w, s = eff(m, "tp_strand_w"), eff(m, "tp_strand_s")
    names = list(m.coef().index)
    i, j = names.index("tp_strand_w"), names.index("tp_strand_s")
    V = np.asarray(m._vcov)
    d = w["coef"] - s["coef"]
    se = float(np.sqrt(V[i, i] + V[j, j] - 2 * V[i, j]))
    p1 = float(stats.norm.cdf(d / se))  # one-sided: winter more negative
    out["H2"] = dict(winter=w, summer=s, diff=d, diff_se=se, p_one_sided=p1,
                     verdict="pass" if d < 0 and p1 < 0.05 else "fail")


def rings(S, W, out):
    res = {}
    for a, b in [(0, 5), (5, 15), (15, 30)]:
        P = stacked_panel(S, W, a, b, R)
        res[f"{a}-{b}"] = eff(fit(P), "tp_strand")
    c = [res[k]["coef"] for k in ["0-5", "5-15", "15-30"]]
    ok = c[0] <= c[1] <= c[2] and res["15-30"]["lo"] <= 1 <= res["15-30"]["hi"]
    out["H3"] = dict(rings=res, verdict="pass" if ok else "fail")


def placebo_dates(S, W, out):
    P = stacked_panel(S, W, 0, R, R, shift=-20)
    r = eff(fit(P), "tp_strand")
    r["stacks"] = int(P["stack"].nunique())
    r["verdict"] = "pass" if r["lo"] <= 1 <= r["hi"] else "fail"
    out["K2"] = r


def recovery(P, out, draws=50, seed=7):
    rng = np.random.default_rng(seed)
    base = eff(fit(P), "tp_strand")["irr"]
    mask = ((P.treated == 1) & (P.post == 1) & (P.strand == 1)).values
    ratios = []
    for _ in range(draws):
        Q = P.copy()
        Q.loc[mask, "n"] = rng.binomial(Q.loc[mask, "n"].astype(int).values, 0.7)
        ratios.append(eff(fit(Q), "tp_strand")["irr"] / base)
    med = float(np.median(ratios))
    out["K4"] = dict(base_irr=base, median_ratio=med, q10=float(np.quantile(ratios, 0.1)),
                     q90=float(np.quantile(ratios, 0.9)), draws=draws,
                     verdict="pass" if 0.62 <= med <= 0.78 else "fail")


ROCKS = [  # name, first lit, regex, exclusion regex (other places sharing the name)
    ("Smalls", 1776, r"\bSmalls\b", None),
    ("Longships", 1795, r"Longships", None),
    ("South Rock", 1797, r"South Rock", None),
    ("Bell Rock", 1811, r"Bell Rock|Inchcape", None),
    ("Tuskar", 1815, r"Tuskar", None),
    ("Haulbowline", 1824, r"Haulbowline", r"Cork|Queenstown|Cove\b|Spike"),
    ("Skerryvore", 1844, r"Skerryvore", None),
    ("Fastnet", 1854, r"Fastnet", None),
    ("Bishop Rock", 1858, r"Bishop Rock|Bishop's Rock", None),
    ("Hanois", 1862, r"Hanois", None),
    ("Wolf Rock", 1870, r"Wolf Rock", None),
    ("Dhu Heartach", 1872, r"Dhu Heartach|Dubh Artach|Dhuheartach", None),
    ("Chicken Rock", 1875, r"Chicken Rock", None),
]


def rocks(out):
    allw = pd.read_parquet(DER / "wp_wrecks_parsed.parquet")
    loc = pd.read_parquet(DER / "wrecks_located.parquet")
    den = loc.groupby("year").size()
    rows, num_post, exp_post, num_pre = [], 0, 0.0, 0
    for name, T, rx, ex in ROCKS:
        hit = allw.loss.str.contains(rx, regex=True)
        if ex:
            hit &= ~allw.loss.str.contains(ex, regex=True)
        c = allw[hit].groupby("year").size()
        pre_y = range(T - 15, T)
        post_y = range(T + 1, T + 16)
        npre, npost = int(c.reindex(pre_y).fillna(0).sum()), int(c.reindex(post_y).fillna(0).sum())
        dpre, dpost = float(den.reindex(pre_y).fillna(0).sum()), float(den.reindex(post_y).fillna(0).sum())
        e = npre * dpost / dpre if dpre else 0.0
        rows.append(dict(rock=name, T=T, pre=npre, post=npost, den_pre=dpre, den_post=dpost,
                         expected_post=e))
        num_post += npost
        exp_post += e
        num_pre += npre
    ratio = num_post / exp_post if exp_post else float("nan")
    se = np.sqrt(1 / max(num_post, 0.5) + 1 / max(num_pre, 0.5))
    hi = float(ratio * np.exp(1.96 * se))
    out["K0"] = dict(rocks=rows, ratio=float(ratio), lo=float(ratio * np.exp(-1.96 * se)), hi=hi,
                     verdict="pass" if ratio < 0.5 and hi < 1 else "fail")


def main():
    S = load_sites()
    W = load_wrecks()
    out = dict(R_km=R, sites=len(S), wrecks=len(W),
               wrecks_by_mech=W.mech.value_counts().to_dict())
    rocks(out)
    print("K0", {k: v for k, v in out["K0"].items() if k != "rocks"}, flush=True)
    P = main_models(S, W, out)
    print("H1", out["H1"], "\nH4", out["H4"], flush=True)
    event_study(P, out)
    print("K1", out["K1"]["verdict"], out["K1"]["wald_p"], flush=True)
    seasons(S, W, out)
    print("H2", out["H2"]["verdict"], flush=True)
    rings(S, W, out)
    print("H3", out["H3"]["verdict"], flush=True)
    placebo_dates(S, W, out)
    print("K2", out["K2"], flush=True)
    if "--no-k4" not in sys.argv:
        recovery(P, out)
        print("K4", out["K4"], flush=True)
    (RES / "round1.json").write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
