"""Exploratory analyses, written after the round 1 results (no verdicts).

E1  Rock towers, post hoc: strandings ON the rock vs at-sea losses OFF it,
    15 years before and after lighting (the registered K0 counted every
    mention, and after lighting the tower itself became a reporting landmark).
E2  Strandings split by how they happened: "driven ashore" (gales, lee
    shores) vs navigational groundings (struck, ran aground, wrecked on).
E3  Main model by era of first lighting (registered as exploratory).
Writes results/exploratory.json.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analysis import ROCKS, eff, fit  # noqa: E402
from build_panel import AT_SEA, DER, load_sites, load_wrecks, stacked_panel  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DRIVEN = r"driven ashore|driven on|was driven|blown ashore"
NAVIG = r"struck|ran aground|run aground|went aground|ran ashore|run ashore|ran on|wrecked on|ran onto"
# names shared with other places, found by reading the K0 hits
ROCK_EXCLUDE = {"Bell Rock": r"Tusket", "Wolf Rock": r"Audierne|France|Finist",
                "Bishop Rock": r"North Bishop", "Chicken Rock": r"Hen and Chicken|North Chicken"}


def e1_rocks(out):
    w = pd.read_parquet(DER / "wp_wrecks_parsed.parquet")
    rows = []
    for name, T, rx, ex in ROCKS:
        h = w.loss.str.contains(rx)
        for e in [ex, ROCK_EXCLUDE.get(name)]:
            if e:
                h &= ~w.loss.str.contains(e)
        sub = w[h & w.year.between(T - 15, T + 15) & (w.year != T)]
        for post in (0, 1):
            s = sub[(sub.year > T) == bool(post)]
            rows.append(dict(rock=name, T=T, post=post,
                             strand=int((s.mechanism == "stranding").sum()),
                             at_sea=int(s.mechanism.isin(AT_SEA).sum())))
    R = pd.DataFrame(rows)
    L = R.melt(id_vars=["rock", "T", "post"], value_vars=["strand", "at_sea"], var_name="mech", value_name="n")
    L = L[L.groupby("rock").n.transform("sum") > 0]
    L["strand"] = (L.mech == "strand").astype(int)
    m = smf.poisson("n ~ C(rock):C(mech) + C(rock):post + post:strand", data=L).fit(disp=0)
    b, se = m.params["post:strand"], m.bse["post:strand"]
    out["E1_rocks"] = dict(table=R.to_dict("records"), irr=float(np.exp(b)),
                           lo=float(np.exp(b - 1.96 * se)), hi=float(np.exp(b + 1.96 * se)),
                           totals=R.groupby("post")[["strand", "at_sea"]].sum().to_dict())


def e2_split(S, W, out):
    res = {}
    for label, rx_keep in [("navigational", NAVIG), ("driven_ashore", DRIVEN)]:
        drv = W.loss.str.contains(DRIVEN, case=False)
        if label == "navigational":
            keep = (W.mech == "at_sea") | ((W.mech == "strand") & ~drv & W.loss.str.contains(NAVIG, case=False))
        else:
            keep = (W.mech == "at_sea") | ((W.mech == "strand") & drv)
        V = W[keep]
        P = stacked_panel(S, V, 0, 10, 10)
        m = fit(P)
        res[label] = dict(ddd=eff(m, "tp_strand"), n_strand=int((V.mech == "strand").sum()))
        P5 = stacked_panel(S, V, 0, 5, 10)
        res[label]["ddd_0_5km"] = eff(fit(P5), "tp_strand")
    out["E2_split"] = res


def e3_era(S, W, out):
    P = stacked_panel(S, W, 0, 10, 10)
    res = {}
    for lab, (a, b) in {"1765-1829": (1765, 1829), "1830-1859": (1830, 1859), "1860-1898": (1860, 1898)}.items():
        Q = P[P["T"].between(a, b)]
        res[lab] = dict(stacks=int(Q["stack"].nunique()), ddd=eff(fit(Q), "tp_strand"))
    out["E3_era"] = res


def main():
    out = {}
    e1_rocks(out)
    print("E1", {k: v for k, v in out["E1_rocks"].items() if k != "table"}, flush=True)
    S, W = load_sites(), load_wrecks()
    e2_split(S, W, out)
    for k, v in out["E2_split"].items():
        print("E2", k, v["n_strand"], round(v["ddd"]["irr"], 3), round(v["ddd"]["lo"], 3), round(v["ddd"]["hi"], 3),
              "| 0-5 km", round(v["ddd_0_5km"]["irr"], 3), round(v["ddd_0_5km"]["lo"], 3), round(v["ddd_0_5km"]["hi"], 3), flush=True)
    e3_era(S, W, out)
    for k, v in out["E3_era"].items():
        print("E3", k, v["stacks"], round(v["ddd"]["irr"], 3), round(v["ddd"]["lo"], 3), round(v["ddd"]["hi"], 3), flush=True)
    (ROOT / "results" / "exploratory.json").write_text(json.dumps(out, indent=2, default=float))


if __name__ == "__main__":
    main()
