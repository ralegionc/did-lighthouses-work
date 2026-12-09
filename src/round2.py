"""Round 2 (PREREGISTRATION_ROUND2.md): P1-P4, C1-C4. Writes results/round2.json."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analysis import eff, fit  # noqa: E402
from build_panel import AT_SEA, DER, load_sites, load_wrecks, project, stacked_panel  # noqa: E402
from round2_hazards import LIGHTSHIP_SITES, LIT, PLACEBO, PLACEBO_XY, PSEUDO_YEARS  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
WIN = 15


def load():
    w = pd.read_parquet(DER / "wp_wrecks_parsed.parquet")
    w = w[w.year.between(1750, 1913)].copy()
    w["cls"] = np.where(w.mechanism == "stranding", "strand",
                        np.where(w.mechanism.isin(AT_SEA), "at_sea", "other"))
    loc = pd.read_parquet(DER / "wrecks_located.parquet")
    loc = loc[loc.year.between(1750, 1913)]
    loc_cls = np.where(loc.mechanism == "stranding", "strand",
                       np.where(loc.mechanism.isin(AT_SEA), "at_sea", "other"))
    den = pd.crosstab(loc.year, loc_cls)
    return w, den


def hits(w, rx, ex):
    h = w.loss.str.contains(rx, regex=True)
    if ex:
        h &= ~w.loss.str.contains(ex, regex=True)
    return w[h]


def events(w, den, items):
    """items: list of (name, T). Returns per-event before/after counts."""
    rows = []
    for name, T, rx, ex in items:
        h = hits(w, rx, ex)
        pre_y, post_y = range(T - WIN, T), range(T + 1, T + WIN + 1)
        r = dict(hazard=name, T=T)
        for cls in ("strand", "at_sea"):
            c = h[h.cls == cls].groupby("year").size()
            r[f"{cls}_pre"] = int(c.reindex(pre_y).fillna(0).sum())
            r[f"{cls}_post"] = int(c.reindex(post_y).fillna(0).sum())
            dpre = float(den[cls].reindex(pre_y).fillna(0).sum())
            dpost = float(den[cls].reindex(post_y).fillna(0).sum())
            r[f"{cls}_exp_post"] = r[f"{cls}_pre"] * dpost / dpre if dpre else 0.0
        rows.append(r)
    return pd.DataFrame(rows)


def pooled(E, cls):
    o, e, pre = E[f"{cls}_post"].sum(), E[f"{cls}_exp_post"].sum(), E[f"{cls}_pre"].sum()
    if e == 0:
        return dict(ratio=float("nan"), lo=float("nan"), hi=float("nan"), post=int(o), pre=int(pre))
    ratio = o / e
    se = np.sqrt(1 / max(o, 0.5) + 1 / max(pre, 0.5))
    return dict(ratio=float(ratio), lo=float(ratio * np.exp(-1.96 * se)),
                hi=float(ratio * np.exp(1.96 * se)), post=int(o), pre=int(pre), expected_post=float(e))


def on_off(E):
    L = E.melt(id_vars=["hazard"], value_vars=["strand_pre", "strand_post", "at_sea_pre", "at_sea_post"])
    L["mech"] = L.variable.str.rsplit("_", n=1).str[0]
    L["post"] = (L.variable.str.endswith("post")).astype(int)
    L["strand"] = (L.mech == "strand").astype(int)
    L = L[L.groupby("hazard").value.transform("sum") > 0]
    import statsmodels.api as sm
    # GLM (IRLS) instead of discrete Poisson: the Newton fit returned NaN with
    # many all-zero hazard cells (implementation fix, 2026-12-08)
    m = smf.glm("value ~ C(hazard):C(mech) + C(hazard):post + post:strand", data=L,
                family=sm.families.Poisson()).fit()
    b, se = m.params["post:strand"], m.bse["post:strand"]
    return dict(irr=float(np.exp(b)), lo=float(np.exp(b - 1.96 * se)), hi=float(np.exp(b + 1.96 * se)))


def placebo_events(S_all):
    tree_xy = S_all[["x", "y"]].values
    first = S_all.first_lit.values
    items = []
    for name, rx, ex in PLACEBO:
        lat, lon = PLACEBO_XY[name]
        x, y = project([lat], [lon])
        d = np.hypot(tree_xy[:, 0] - x[0], tree_xy[:, 1] - y[0]) / 1000
        near = first[d <= 10]
        for Y in PSEUDO_YEARS:
            if any(Y - WIN <= t <= Y + WIN for t in near):
                continue
            items.append((name, Y, rx, ex))
    return items


def sites_with_lightships():
    S = load_sites()
    lat = [r[2] for r in LIGHTSHIP_SITES]
    lon = [r[3] for r in LIGHTSHIP_SITES]
    x, y = project(lat, lon)
    nxt = int(S.site.max()) + 1
    merged = []
    for i, (name, yr, la, lo, src) in enumerate(LIGHTSHIP_SITES):
        d = np.hypot(S.x - x[i], S.y - y[i]) / 1000
        if (d <= 2).any():
            j = d.idxmin()
            S.loc[j, "first_lit"] = min(S.loc[j, "first_lit"], yr)
            merged.append(name)
            continue
        S.loc[len(S)] = dict(site=nxt, name=name, names=name, n_lights=1, first_lit=float(yr), lat=la, lon=lo,
                             x=x[i], y=y[i], page="lightship", focal_m=np.nan, text=src)
        nxt += 1
    return S, merged


def main():
    w, den = load()
    out = {}
    E = events(w, den, [(n, T, rx, ex) for n, T, rx, ex, _ in LIT])
    E["kind"] = [k for *_, k in LIT]
    out["events"] = E.to_dict("records")
    p1 = pooled(E, "strand")
    p1["verdict"] = "pass" if p1["ratio"] <= 0.67 and p1["hi"] < 1 else "fail"
    out["P1"] = p1
    out["C2"] = dict(pre_strandings=p1["pre"], verdict="pass" if p1["pre"] >= 40 else "fail (underpowered)")
    top = E.sort_values("strand_pre", ascending=False).hazard.iloc[0]
    c3 = pooled(E[E.hazard != top], "strand")
    c3.update(dropped=top, verdict="pass" if c3["hi"] < 1 else "fail")
    out["C3"] = c3
    out["C4"] = {k: pooled(E[E.kind == k], "strand") for k in ("tower", "lightship")}
    p2 = on_off(E)
    p2["verdict"] = "pass" if p2["irr"] < 0.5 and p2["hi"] < 1 else "fail"
    out["P2"] = p2
    p3 = pooled(E, "at_sea")
    p3["verdict"] = "pass" if p3["ratio"] >= 1.5 and p3["lo"] > 1 else "fail"
    out["P3"] = p3
    S2, merged = sites_with_lightships()
    PE = placebo_events(S2)
    EP = events(w, den, PE)
    c1 = pooled(EP, "strand")
    c1.update(n_events=len(EP), verdict="pass" if c1["lo"] <= 1 <= c1["hi"] else "fail")
    c1["at_sea"] = pooled(EP, "at_sea")
    out["C1"] = c1
    out["placebo_events"] = EP.to_dict("records")
    for k in ("P1", "C2", "C3", "P2", "P3", "C1"):
        print(k, {a: b for a, b in out[k].items() if a not in ("at_sea",)}, flush=True)
    print("C4", out["C4"], flush=True)
    W = load_wrecks()
    P = stacked_panel(S2, W, 0, 10, 10)
    p4 = eff(fit(P), "tp_strand")
    p4.update(stacks=int(P["stack"].nunique()), lightships_added=len(LIGHTSHIP_SITES) - len(merged),
              merged_into_existing=merged, at_sea=eff(fit(P), "tp"),
              verdict="pass" if p4["hi"] < 1 else "fail")
    out["P4"] = p4
    print("P4", {k: v for k, v in p4.items() if k != "at_sea"}, flush=True)
    (ROOT / "results" / "round2.json").write_text(json.dumps(out, indent=2, default=float))


if __name__ == "__main__":
    main()
