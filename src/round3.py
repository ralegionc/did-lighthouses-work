"""Round 3 (PREREGISTRATION_ROUND3.md): R1-R6, K1-K4. Writes results/round3.json."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analysis import FE, eff, fit  # noqa: E402
from build_panel import DER, load_sites, load_wrecks, project, stacked_panel  # noqa: E402
from exploratory import DRIVEN, NAVIG  # noqa: E402
from round2 import load as load_wp  # noqa: E402
from round2_hazards import LIGHTSHIP_SITES, LIT  # noqa: E402
from round3_hazards import (EXTRA_LIGHTS, EXTRA_LIGHTSHIPS, GB_PLACEBO, IRL_LIT, IRL_PLACEBO, OFF,  # noqa: E402
                            PSEUDO_YEARS)

ROOT = Path(__file__).resolve().parents[1]
WIN = 15
LIGHT_WORD = r"Light ?(?:ship|vessel|house|boat)|Lightship|Lightvessel|Lighthouse|\bLight\b"


# ---------------------------------------------------------------- estimator
def hazard_table(rec, den, items, cls_col=None, cls=None):
    """rec: DataFrame with year and text column `t`; den: Series of national
    counts by year. items: (name, T, rx, ex). Returns long table hazard x post."""
    rows = []
    for name, T, rx, ex in items:
        h = rec.t.str.contains(rx, regex=True)
        if ex:
            h &= ~rec.t.str.contains(ex, regex=True)
        sub = rec[h]
        if cls_col is not None:
            sub = sub[sub[cls_col] == cls]
        c = sub.groupby("year").size()
        for post, yrs in ((0, range(T - WIN, T)), (1, range(T + 1, T + WIN + 1))):
            rows.append(dict(hazard=f"{name}@{T}", post=post, n=int(c.reindex(yrs).fillna(0).sum()),
                             d=float(den.reindex(yrs).fillna(0).sum())))
    return pd.DataFrame(rows)


def glm_post(D):
    D = D[D.groupby("hazard").n.transform("sum") > 0].copy()
    D = D[D.d > 0]
    if D.hazard.nunique() < 2:
        return dict(irr=float("nan"), lo=float("nan"), hi=float("nan"), hazards=int(D.hazard.nunique()))
    m = smf.glm("n ~ C(hazard) + post", data=D, offset=np.log(D.d), family=sm.families.Poisson()).fit(
        cov_type="cluster", cov_kwds={"groups": pd.factorize(D.hazard)[0]})
    b, se = m.params["post"], m.bse["post"]
    pre = D[D.post == 0].set_index("hazard")
    pst = D[D.post == 1].set_index("hazard")
    q = pst.d / (pst.d + pre.d)
    share_obs = pst.n / (pst.n + pre.n)
    fewer = int((share_obs < q).sum())
    k = len(q)
    return dict(irr=float(np.exp(b)), lo=float(np.exp(b - 1.96 * se)), hi=float(np.exp(b + 1.96 * se)),
                p=float(2 * stats.norm.sf(abs(b / se))), hazards=k, pre=int(pre.n.sum()), post=int(pst.n.sum()),
                fewer_after=fewer, sign_p=float(stats.binomtest(fewer, k).pvalue))


def loo(D):
    hs = D[D.groupby("hazard").n.transform("sum") > 0].hazard.unique()
    res = {h: glm_post(D[D.hazard != h]) for h in hs}
    lo = min(res.items(), key=lambda kv: kv[1]["irr"])
    hi = max(res.items(), key=lambda kv: kv[1]["irr"])
    crosses = [h for h, r in res.items() if not np.isnan(r["hi"]) and (r["hi"] < 1) != (glm_post(D)["hi"] < 1)]
    return dict(min=dict(dropped=lo[0], **lo[1]), max=dict(dropped=hi[0], **hi[1]), ci_crosses_when_dropped=crosses)


# ---------------------------------------------------------------- sites for placebo windows
def all_light_positions():
    S = load_sites()
    extra = [(n, y, la, lo) for n, y, la, lo, *_ in LIGHTSHIP_SITES] + list(EXTRA_LIGHTSHIPS) + list(EXTRA_LIGHTS)
    x, y = project([e[2] for e in extra], [e[3] for e in extra])
    xy = np.vstack([S[["x", "y"]].values, np.c_[x, y]])
    first = np.r_[S.first_lit.values, [e[1] for e in extra]]
    return xy, first


def placebo_items(placebo, xyjson):
    xy, first = all_light_positions()
    items = []
    for name, rx, ex in placebo:
        la, lo = xyjson[name]
        px, py = project([la], [lo])
        d = np.hypot(xy[:, 0] - px[0], xy[:, 1] - py[0]) / 1000
        near = first[d <= 10]
        for Y in PSEUDO_YEARS:
            if any(Y - WIN <= t <= Y + WIN for t in near):
                continue
            items.append((name, Y, rx, ex))
    return items


# ---------------------------------------------------------------- Irish inventory
def load_wiid():
    ir = pd.read_csv(ROOT / "data/raw/ireland/wiid.csv", encoding="utf-8-sig", low_memory=False)
    ir["year"] = pd.to_numeric(ir.Date_of_Loss_Year_Only, errors="coerce")
    ir = ir[ir.year.between(1750, 1913)].copy()
    ir["year"] = ir.year.astype(int)
    ir["t"] = ir["Place of Loss"].fillna("")
    ir["pos"] = np.where(ir.t.str.contains(OFF, regex=True, case=False), "off", "on")
    return ir


def irish(out, xyjson):
    ir = load_wiid()
    den = ir.groupby("year").size()
    items = [(n, T, rx, ex) for n, T, rx, ex in IRL_LIT]
    Don = hazard_table(ir, den, items, "pos", "on")
    Doff = hazard_table(ir, den, items, "pos", "off")
    r1 = glm_post(Don)
    r1["verdict"] = "pass" if r1["irr"] <= 0.67 and r1["hi"] < 1 else "fail"
    r2 = glm_post(Doff)
    r2["verdict"] = "pass" if r2["irr"] >= 1.5 and r2["lo"] > 1 else "fail"
    out["R1"], out["R2"] = r1, r2
    out["K3"] = dict(pre_on=r1["pre"], verdict="pass" if r1["pre"] >= 40 else "fail (underpowered)")
    L = loo(Don)
    out["K4"] = L | dict(verdict="fail" if L["ci_crosses_when_dropped"] else "pass")
    out["R1_loo"] = L
    out["R2_loo"] = loo(Doff)
    PI = placebo_items(IRL_PLACEBO, xyjson)
    k1 = glm_post(hazard_table(ir, den, PI, "pos", "on"))
    k1.update(events=len(PI), verdict="pass" if k1["lo"] <= 1 <= k1["hi"] else "fail")
    k1["off"] = glm_post(hazard_table(ir, den, PI, "pos", "off"))
    out["K1"] = k1
    out["irish_counts"] = pd.concat([Don.assign(pos="on"), Doff.assign(pos="off")]).to_dict("records")


# ---------------------------------------------------------------- British hazards (round-2 data)
def british(out, xyjson):
    w, den = load_wp()
    w = w.rename(columns={"loss": "t"})
    dstr = den["strand"]
    items = [(n, T, rx, ex) for n, T, rx, ex, _ in LIT]
    kinds = {f"{n}@{T}": k for n, T, _, _, k in LIT}
    D = hazard_table(w, dstr, items, "cls", "strand")
    D["kind"] = D.hazard.map(kinds)
    wl = w[~w.t.str.contains(LIGHT_WORD, regex=True)]
    Dl = hazard_table(wl, dstr, items, "cls", "strand")
    Dl["kind"] = Dl.hazard.map(kinds)
    r6 = dict(all=glm_post(D), towers=glm_post(D[D.kind == "tower"]),
              lightship_banks_no_light_word=glm_post(Dl[Dl.kind == "lightship"]),
              at_sea_all=glm_post(hazard_table(w, den["at_sea"], items, "cls", "at_sea")),
              loo=loo(D))
    out["R6"] = r6
    PG = placebo_items(GB_PLACEBO, xyjson)
    k2 = glm_post(hazard_table(w, dstr, PG, "cls", "strand"))
    k2.update(events=len(PG), verdict="pass" if k2["lo"] <= 1 <= k2["hi"] else "fail")
    out["K2"] = k2


# ---------------------------------------------------------------- night
def night_hours(lat, month):
    doy = np.array([15, 46, 74, 105, 135, 166, 196, 227, 258, 288, 319, 349])[np.asarray(month, int) - 1]
    dec = np.radians(23.44) * np.sin(2 * np.pi * (284 + doy) / 365)
    cosh = np.clip(-np.tan(np.radians(lat)) * np.tan(dec), -1, 1)
    return 24 - 2 * np.degrees(np.arccos(cosh)) / 15


def lincomb(m, names, weights):
    b = m.coef()
    V = m._vcov
    idx = [list(b.index).index(n) for n in names]
    w = np.zeros(len(b))
    w[idx] = weights
    est, se = float(w @ b.values), float(np.sqrt(w @ V @ w))
    return dict(irr=float(np.exp(est)), lo=float(np.exp(est - 1.96 * se)), hi=float(np.exp(est + 1.96 * se)),
                p=float(2 * stats.norm.sf(abs(est / se))))


def night(out):
    S = load_sites()
    W = load_wrecks()
    keep = (W.mech == "at_sea") | ((W.mech == "strand") & ~W.loss.str.contains(DRIVEN, case=False)
                                   & W.loss.str.contains(NAVIG, case=False))
    W = W[keep & W.month.notna()].copy()
    nh = night_hours(W.lat.values, W.month.values)
    W["season"] = np.where(nh >= 14, "winter", np.where(nh < 10, "summer", None))
    out["R3_counts"] = W.groupby(["season", "mech"]).size().rename("n").reset_index().astype(str).to_dict("records")
    P = stacked_panel(S, W, 0, 10, 10, by_season=True)
    P["long"] = (P.season == "winter").astype(int)
    for v in ("tp", "tp_strand"):
        P[v + "_long"] = P[v] * P.long
        P[v + "_short"] = P[v] * (1 - P.long)
    fe = "stack^site^mech^season + stack^year^mech^season"
    m = fit(P, rhs="tp_long + tp_short + tp_strand_long + tp_strand_short", fe=fe)
    r3 = dict(long=eff(m, "tp_strand_long"), short=eff(m, "tp_strand_short"),
              long_vs_short=lincomb(m, ["tp_strand_long", "tp_strand_short"], [1, -1]),
              stacks=int(P["stack"].nunique()))
    r3["verdict"] = "pass" if r3["long_vs_short"]["hi"] < 1 else "fail"
    out["R3"] = r3


# ---------------------------------------------------------------- lifeboats
def lifeboat_sites():
    lb = pd.read_parquet(DER / "lifeboats.parquet").dropna(subset=["lat", "lon", "opened"])
    lb = lb[lb.lat.between(49, 61.5) & lb.lon.between(-11.5, 2.6)].reset_index(drop=True)
    x, y = project(lb.lat.values, lb.lon.values)
    return pd.DataFrame(dict(site=np.arange(len(lb)), name=lb.station, first_lit=lb.opened.astype(float),
                             lat=lb.lat, lon=lb.lon, x=x, y=y))


def lifeboats(out):
    W = load_wrecks()
    L = lifeboat_sites()
    P = stacked_panel(L, W, 0, 10, 10, t_max=1898)
    P = P[P["T"] >= 1800]
    m = fit(P)
    r4 = dict(strandings=lincomb(m, ["tp", "tp_strand"], [1, 1]), at_sea=eff(m, "tp"),
              strand_vs_at_sea=eff(m, "tp_strand"), stacks=int(P["stack"].nunique()))
    r4["reporting_rises"] = bool(r4["strandings"]["lo"] > 1)
    out["R4"] = r4
    # R5: coast panel with a lifeboat indicator
    S = load_sites()
    P = stacked_panel(S, W, 0, 10, 10)
    base = eff(fit(P), "tp_strand")
    tree = cKDTree(L[["x", "y"]].values)
    sxy = S.set_index("site")[["x", "y"]]
    near_open = {s: np.sort(L.first_lit.values[tree.query_ball_point(sxy.loc[s].values, 10_000)])
                 for s in P.site.unique()}
    first_open = {s: (v[0] if len(v) else np.inf) for s, v in near_open.items()}
    P["lb"] = (P.year >= P.site.map(first_open)).astype(int)
    P["lb_strand"] = P.lb * P.strand
    m = fit(P, rhs="tp + tp_strand + lb + lb_strand")
    r5 = dict(baseline=base, with_lifeboat=eff(m, "tp_strand"), lifeboat_strand=eff(m, "lb_strand"))
    r5["change_pp"] = 100 * (r5["with_lifeboat"]["irr"] - base["irr"])
    r5["verdict"] = "pass" if abs(r5["change_pp"]) <= 5 else "fail"
    out["R5"] = r5


# ---------------------------------------------------------------- UKHO (descriptive)
def ukho(out):
    import geopandas as gpd
    f = ROOT / "data/raw/emodnet/EMODnet_HA_Heritage_WW_Wrecks_20241226/EMODnet_HA_Heritage_WW_Wrecks_20241226.gdb"
    g = gpd.read_file(f).to_crs(4326).cx[-11.5:2.6, 49:61.5]
    g["year"] = pd.to_numeric(g.date_sunk.astype(str).str[:4], errors="coerce")
    g = g[g.year.between(1750, 1913)]
    x, y = project(g.geometry.y.values, g.geometry.x.values)
    xy, first = all_light_positions()
    tree = cKDTree(np.c_[x, y])
    pre = post = 0
    for (lx, ly), T in zip(xy, first):
        if not (1765 <= T <= 1898):
            continue
        yrs = g.year.values[tree.query_ball_point([lx, ly], 2000)]
        pre += int(((yrs >= T - WIN) & (yrs < T)).sum())
        post += int(((yrs > T) & (yrs <= T + WIN)).sum())
    out["UKHO"] = dict(dated_1750_1913=int(len(g)), within_2km_pre=pre, within_2km_post=post,
                       national_pre1850=int((g.year < 1850).sum()))


def main():
    out = {}
    xyjson = json.loads((DER / "round3_placebo_xy.json").read_text())
    for step in (irish, british):
        step(out, xyjson)
    night(out)
    lifeboats(out)
    ukho(out)
    for k in ("R1", "R2", "K1", "K3", "R3", "R4", "R5", "K2", "UKHO"):
        v = out[k]
        print(k, json.dumps(v, default=float)[:600], flush=True)
    print("K4", out["K4"]["verdict"], out["K4"]["ci_crosses_when_dropped"])
    print("R6", json.dumps({k: v for k, v in out["R6"].items() if k != "loo"}, default=float)[:900])
    (ROOT / "results" / "round3.json").write_text(json.dumps(out, indent=2, default=float))


if __name__ == "__main__":
    main()
