"""Round 3 exploratory (after results, no verdicts): unpack R3.
Y1  R3's long/short split for at-sea losses and groundings separately.
Y2  Same split for driven-ashore strandings (gales; lights should not matter).
Y3  Three darkness bins with the middle bin kept.
Writes results/round3_exploratory.json."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analysis import eff, fit  # noqa: E402
from build_panel import load_sites, load_wrecks, stacked_panel  # noqa: E402
from exploratory import DRIVEN, NAVIG  # noqa: E402
from round3 import lincomb, night_hours  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FE = "stack^site^mech^season + stack^year^mech^season"


def run(W, S, lo_cut, hi_cut):
    nh = night_hours(W.lat.values, W.month.values)
    W = W.copy()
    W["season"] = np.where(nh >= hi_cut, "winter", np.where(nh < lo_cut, "summer", None))
    P = stacked_panel(S, W, 0, 10, 10, by_season=True)
    P["long"] = (P.season == "winter").astype(int)
    for v in ("tp", "tp_strand"):
        P[v + "_long"] = P[v] * P.long
        P[v + "_short"] = P[v] * (1 - P.long)
    m = fit(P, rhs="tp_long + tp_short + tp_strand_long + tp_strand_short", fe=FE)
    return dict(at_sea_long=eff(m, "tp_long"), at_sea_short=eff(m, "tp_short"),
                strand_long=lincomb(m, ["tp_long", "tp_strand_long"], [1, 1]),
                strand_short=lincomb(m, ["tp_short", "tp_strand_short"], [1, 1]),
                ddd_long=eff(m, "tp_strand_long"), ddd_short=eff(m, "tp_strand_short"))


def main():
    S = load_sites()
    W = load_wrecks()
    W = W[W.month.notna()]
    drv = W.loss.str.contains(DRIVEN, case=False)
    nav = (W.mech == "at_sea") | ((W.mech == "strand") & ~drv & W.loss.str.contains(NAVIG, case=False))
    dr = (W.mech == "at_sea") | ((W.mech == "strand") & drv)
    out = {"Y1_navigational": run(W[nav], S, 10, 14), "Y2_driven_ashore": run(W[dr], S, 10, 14),
           "Y3_navigational_split_at_12h": run(W[nav], S, 12, 12)}
    for k, v in out.items():
        print(k, {a: (round(b["irr"], 2), round(b["lo"], 2), round(b["hi"], 2)) for a, b in v.items()})
    (ROOT / "results" / "round3_exploratory.json").write_text(json.dumps(out, indent=2, default=float))


if __name__ == "__main__":
    main()
