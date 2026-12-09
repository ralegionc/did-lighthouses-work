"""Figures from results/round1.json and the panel data."""
import json
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import LineCollection
from shapely.geometry import box

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_panel import load_sites, load_wrecks  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)
RES = json.loads((ROOT / "results" / "round1.json").read_text())

NIGHT = "#070b14"
INK = "#d9dee8"
MUTED = "#7d8799"
LIGHT = "#ffd36b"
WRECK = "#ff5a5f"
SEA = "#4da3ff"


def plain_log(ax):
    from matplotlib.ticker import FixedLocator, NullLocator, FormatStrFormatter
    lo, hi = ax.get_ylim()
    t = [v for v in [0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4] if lo <= v <= hi]
    ax.yaxis.set_major_locator(FixedLocator(t))
    ax.yaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_major_formatter(FormatStrFormatter("%.1f"))


def land():
    g = gpd.read_file(f"zip://{ROOT / 'data/raw/coast/ne_10m_land.zip'}")
    lines = gpd.GeoDataFrame(geometry=g.boundary, crs=g.crs)
    return lines.clip(box(-11.5, 49.0, 2.6, 61.5)).to_crs(3035)


def hero():
    """Small multiples: lit coast and the decade's strandings, 1770-1890."""
    S, W = load_sites(), load_wrecks()
    L = land()
    years = [1770, 1800, 1830, 1860, 1890]
    fig, axes = plt.subplots(1, 5, figsize=(20, 7.4), facecolor=NIGHT)
    for ax, y in zip(axes, years):
        ax.set_facecolor(NIGHT)
        L.plot(ax=ax, color="#33405e", linewidth=0.35)
        w = W[(W.mech == "strand") & W.year.between(y - 9, y)]
        ax.scatter(w.x, w.y, s=2.2, color=WRECK, alpha=0.35, linewidths=0)
        lit = S[S.first_lit <= y]
        for sz, a in [(160, 0.07), (60, 0.16), (18, 0.45)]:
            ax.scatter(lit.x, lit.y, s=sz, color=LIGHT, alpha=a, linewidths=0)
        ax.scatter(lit.x, lit.y, s=2.5, color="#fff6d8", linewidths=0)
        new = S[S.first_lit.between(y - 29, y)]
        ax.scatter(new.x, new.y, s=40, facecolors="none", edgecolors=LIGHT, linewidths=0.6, alpha=0.9)
        ax.text(0.03, 0.97, f"{y}", color=INK, fontsize=17, transform=ax.transAxes, va="top")
        ax.text(0.02, 0.01, f"{len(lit)} lights\n{len(w):,} strandings {y-9}-{y}",
                transform=ax.transAxes, color=MUTED, fontsize=9, va="bottom")
        x0, y0, x1, y1 = L.total_bounds
        ax.set_xlim(x0, x1)
        ax.set_ylim(y0, y1)
        ax.set_aspect("equal")
        ax.axis("off")
    h1 = RES["H1"]
    fig.text(0.012, 0.965, "The lighting of the British and Irish coasts", color=INK, fontsize=21, ha="left")
    fig.text(0.012, 0.925,
             f"Gold: lights lit by that year (rings: lit in the last 30 years). Red: strandings in the ten years before. "
             f"Within 10 km of a new light, strandings relative to at-sea losses changed by "
             f"{(h1['irr'] - 1) * 100:+.0f}% (95% CI {(h1['lo'] - 1) * 100:+.0f}% to {(h1['hi'] - 1) * 100:+.0f}%).",
             color=MUTED, fontsize=11, ha="left")
    plt.subplots_adjust(left=0.005, right=0.995, bottom=0.0, top=0.9, wspace=0.02)
    fig.savefig(FIG / "hero_lit_coast.png", dpi=170, facecolor=NIGHT)
    plt.close(fig)


def event():
    b = RES["K1"]["bins"]
    a = RES["event_atsea"]
    order = [("m15", -13), ("m10", -8), ("ref", -3), ("p1", 3), ("p6", 8), ("p11", 13)]
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    for src, col, lab, dx in [(b, WRECK, "strandings vs at-sea (DDD)", -0.35), (a, SEA, "at-sea losses", 0.35)]:
        xs, ys, lo, hi = [], [], [], []
        for k, x in order:
            if k == "ref":
                xs.append(x + dx); ys.append(1); lo.append(1); hi.append(1)
                continue
            xs.append(x + dx); ys.append(src[k]["irr"]); lo.append(src[k]["lo"]); hi.append(src[k]["hi"])
        ax.errorbar(xs, ys, yerr=[np.array(ys) - lo, np.array(hi) - ys], fmt="o", color=col,
                    capsize=3, label=lab)
    ax.axhline(1, color="grey", lw=0.8)
    ax.axvline(0, color="grey", lw=0.8, ls=":")
    ax.set_yscale("log")
    plain_log(ax)
    ax.set_xlabel("years from first lighting (5-year bins; -5..-1 is the reference)")
    ax.set_ylabel("rate ratio, treated vs not-yet-lit sites")
    ax.set_title("Event study around first lighting, 10 km radius", loc="left")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIG / "event_study.png", dpi=170)
    plt.close(fig)


def rings_and_seasons():
    r = RES["H3"]["rings"]
    s = RES["H2"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    ks = ["0-5", "5-15", "15-30"]
    ax = axes[0]
    for i, k in enumerate(ks):
        ax.errorbar(i, r[k]["irr"], yerr=[[r[k]["irr"] - r[k]["lo"]], [r[k]["hi"] - r[k]["irr"]]],
                    fmt="o", color=WRECK, capsize=4)
    ax.set_xticks(range(3), [f"{k} km" for k in ks])
    ax.axhline(1, color="grey", lw=0.8)
    ax.set_yscale("log")
    plain_log(ax)
    ax.set_title("H3: by distance from the light", loc="left")
    ax.set_ylabel("strandings vs at-sea, rate ratio")
    ax = axes[1]
    for i, k in enumerate(["winter", "summer"]):
        e = s[k]
        ax.errorbar(i, e["irr"], yerr=[[e["irr"] - e["lo"]], [e["hi"] - e["irr"]]], fmt="o",
                    color=["#3b4cc0", "#e0a030"][i], capsize=4)
    ax.set_xticks(range(2), ["Oct-Mar\n(long nights)", "Apr-Sep\n(short nights)"])
    ax.axhline(1, color="grey", lw=0.8)
    ax.set_yscale("log")
    plain_log(ax)
    ax.set_xlim(-0.5, 1.5)
    ax.set_title("H2: by season", loc="left")
    fig.tight_layout()
    fig.savefig(FIG / "rings_seasons.png", dpi=170)
    plt.close(fig)


def rocks():
    """Registered K0 (all mentions) beside the post-hoc split (on vs off the rock)."""
    EX = json.loads((ROOT / "results" / "exploratory.json").read_text())["E1_rocks"]
    T = pd.DataFrame(EX["table"])
    T = T[T.groupby("rock")[["strand", "at_sea"]].transform("sum").sum(axis=1) > 0]
    order = T.drop_duplicates("rock").sort_values("T")
    fig, ax = plt.subplots(figsize=(10, 5.2))
    y = np.arange(len(order))
    get = lambda r, post, col: int(T[(T.rock == r) & (T.post == post)][col].sum())
    for i, r in enumerate(order.rock):
        for post, dy in [(0, 0.18), (1, -0.18)]:
            st, se = get(r, post, "strand"), get(r, post, "at_sea")
            ax.barh(i - dy, -st, height=0.34, color=WRECK, alpha=1 if post else 0.45)
            ax.barh(i - dy, se, height=0.34, color=SEA, alpha=1 if post else 0.45)
    ax.axvline(0, color="k", lw=0.8)
    ax.set_yticks(y, [f"{r} ({t})" for r, t in zip(order.rock, order["T"])])
    ax.invert_yaxis()
    lim = max(abs(ax.get_xlim()[0]), ax.get_xlim()[1])
    ax.set_xlim(-lim, lim)
    ax.set_xticks(ax.get_xticks(), [str(abs(int(v))) for v in ax.get_xticks()])
    ax.text(0.02, 0.02, "strandings ON the rock", color=WRECK, transform=ax.transAxes, fontsize=10)
    ax.text(0.98, 0.02, "losses at sea OFF the rock", color=SEA, transform=ax.transAxes, ha="right", fontsize=10)
    ax.text(0.98, 0.10, "pale: 15 years before lighting\nsolid: 15 years after", color="grey",
            transform=ax.transAxes, ha="right", fontsize=9)
    tot = EX["totals"]
    k0 = RES["K0"]
    ax.set_title("Rock towers: strandings on the rock {}->{}, losses off it {}->{}; ratio {:.2f} (95% CI {:.2f}-{:.2f}, post hoc)\n"
                 "Registered K0 counted every mention: {:.2f} (CI {:.2f}-{:.2f}), failed".format(
                     tot["strand"]["0"] if "0" in tot["strand"] else tot["strand"][0],
                     tot["strand"]["1"] if "1" in tot["strand"] else tot["strand"][1],
                     tot["at_sea"]["0"] if "0" in tot["at_sea"] else tot["at_sea"][0],
                     tot["at_sea"]["1"] if "1" in tot["at_sea"] else tot["at_sea"][1],
                     EX["irr"], EX["lo"], EX["hi"], k0["ratio"], k0["lo"], k0["hi"]), loc="left", fontsize=10.5)
    fig.tight_layout()
    fig.savefig(FIG / "rock_lights.png", dpi=170)
    plt.close(fig)




def round2():
    r2 = json.loads((ROOT / "results" / "round2.json").read_text())
    x2 = json.loads((ROOT / "results" / "round2_exploratory.json").read_text())
    rows = [
        ("P1  strandings on 40 new hazards", r2["P1"], WRECK, "registered"),
        ("     towers (27)", r2["C4"]["tower"], WRECK, "registered"),
        ("     lightship banks (13)", r2["C4"]["lightship"], WRECK, "registered"),
        ("C3  without Goodwin Sands", r2["C3"], WRECK, "registered"),
        ("C1  placebo: 5 never-lit hazards", r2["C1"], "#888888", "registered"),
        ("X3  new hazards, cleaned (post hoc)", x2["X3_both"], WRECK, "post hoc"),
        ("X4  round-1 rocks, same measure", x2["X4_round1_rocks"], "#b03a2e", "post hoc"),
        ("P3  at-sea losses named after the hazard", r2["P3"], SEA, "registered"),
    ]
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    for i, (lab, e, col, kind) in enumerate(rows):
        ax.errorbar(e["ratio"], i, xerr=[[e["ratio"] - e["lo"]], [e["hi"] - e["ratio"]]], fmt="o",
                    color=col, capsize=3, mfc=col if kind == "registered" else "white")
        ax.text(e["hi"] * 1.04, i, f"{e['ratio']:.2f}", va="center", fontsize=9, color=col)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.invert_yaxis()
    ax.axvline(1, color="grey", lw=0.8)
    ax.set_xscale("log")
    from matplotlib.ticker import FixedLocator, FormatStrFormatter, NullLocator
    ax.xaxis.set_major_locator(FixedLocator([0.25, 0.5, 1, 2, 4]))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_major_formatter(FormatStrFormatter("%g"))
    ax.set_xlim(0.18, 5.5)
    ax.set_xlabel("15 years after lighting vs before, relative to all British and Irish losses of the same type")
    ax.set_title("Round 2: the tower becomes a landmark; strandings on the hazard do not fall\n"
                 "(filled: pre-registered; open: post hoc)", loc="left", fontsize=11)
    fig.tight_layout()
    fig.savefig(FIG / "round2_hazards.png", dpi=170)
    plt.close(fig)


def round3():
    r = json.loads((ROOT / "results" / "round3.json").read_text())
    x = json.loads((ROOT / "results" / "round3_exploratory.json").read_text())
    rows = [
        ("R1  Ireland: losses on lit hazards (13 with records)", r["R1"], WRECK, True),
        ("R2  Ireland: losses off them", r["R2"], SEA, True),
        ("K1  Ireland: 15 never-lit placebo hazards", r["K1"], "#888888", True),
        ("R6  Britain, round-2 hazards, new estimator", r["R6"]["all"], WRECK, True),
        ("R6  Britain, at sea off those hazards", r["R6"]["at_sea_all"], SEA, True),
        ("K2  Britain: 13 never-lit placebo hazards", r["K2"], "#888888", True),
        ("R3  Coast: groundings, long nights", r["R3"]["long"], WRECK, True),
        ("R3  Coast: groundings, short nights", r["R3"]["short"], WRECK, True),
        ("      short nights, absolute (post hoc)", x["Y1_navigational"]["strand_short"], WRECK, False),
        ("      driven ashore, short nights (post hoc)", x["Y2_driven_ashore"]["strand_short"], "#b03a2e", False),
        ("R4  Strandings after a lifeboat station opens", r["R4"]["strandings"], "#6a5acd", True),
    ]
    fig, ax = plt.subplots(figsize=(10, 5.6))
    for i, (lab, e, col, reg) in enumerate(rows):
        ax.errorbar(e["irr"], i, xerr=[[e["irr"] - e["lo"]], [e["hi"] - e["irr"]]], fmt="o", color=col,
                    capsize=3, mfc=col if reg else "white")
        ax.text(min(e["hi"], 5) * 1.09, i, f"{e['irr']:.2f}", va="center", fontsize=9, color=col)
    ax.set_yticks(range(len(rows)), [r_[0] for r_ in rows])
    ax.invert_yaxis()
    ax.axvline(1, color="grey", lw=0.8)
    ax.set_xscale("log")
    from matplotlib.ticker import FixedLocator, FormatStrFormatter, NullLocator
    ax.xaxis.set_major_locator(FixedLocator([0.25, 0.5, 1, 2, 4]))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_major_formatter(FormatStrFormatter("%g"))
    ax.set_xlim(0.2, 7)
    ax.set_xlabel("After first lighting (or lifeboat opening) vs before, relative to trend or controls")
    ax.set_title("Round 3: no clearing in Ireland either; the only drop is in short-night months\n"
                 "(filled: pre-registered; open: post hoc)", loc="left", fontsize=11)
    fig.tight_layout()
    fig.savefig(FIG / "round3.png", dpi=170)
    plt.close(fig)


def round4():
    r = json.loads((ROOT / "results" / "round4.json").read_text())
    r3 = json.loads((ROOT / "results" / "round3_exploratory.json").read_text())
    nb = r["navigational_all_bins"]
    rows = [
        ("Round 3, short nights (seen data, post hoc)", r3["Y1_navigational"]["strand_short"], "#b03a2e", False),
        ("D2  held out: short nights (<10 h)", nb["short"], WRECK, True),
        ("      held out: mid (10-14 h)", nb["mid"], WRECK, True),
        ("D3  held out: long nights (14 h+)", nb["long"], WRECK, True),
        ("D1  held out: long vs short", nb["long_vs_short"], "#6a5acd", True),
        ("G1  driven ashore, short nights", r["G1"], "#888888", True),
        ("G2  at sea, short nights", r["G2"], "#888888", True),
        ("G3  placebo dates, short nights", r["G3"]["D2"], "#888888", True),
        ("S1  pooled with round 3 data, short nights", r["S1"]["D2"], WRECK, False),
    ]
    fig, ax = plt.subplots(figsize=(10, 5))
    for i, (lab, e, col, reg) in enumerate(rows):
        ax.errorbar(e["irr"], i, xerr=[[e["irr"] - e["lo"]], [e["hi"] - e["irr"]]], fmt="o", color=col,
                    capsize=3, mfc=col if reg else "white")
        ax.text(min(e["hi"], 7) * 1.09, i, f"{e['irr']:.2f}", va="center", fontsize=9, color=col)
    ax.set_yticks(range(len(rows)), [r_[0] for r_ in rows])
    ax.invert_yaxis()
    ax.axvline(1, color="grey", lw=0.8)
    ax.set_xscale("log")
    from matplotlib.ticker import FixedLocator, FormatStrFormatter, NullLocator
    ax.xaxis.set_major_locator(FixedLocator([0.25, 0.5, 1, 2, 4, 8]))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_major_formatter(FormatStrFormatter("%g"))
    ax.set_xlim(0.15, 12)
    ax.set_xlabel("Losses within 10 km (navigational groundings unless named), 15 years after lighting vs before, vs controls")
    ax.set_title("Round 4: on 8,011 wrecks no earlier round used, the summer drop does not return" + chr(10)
                 + "(filled: pre-registered; open: post hoc or seen data)", loc="left", fontsize=11)
    fig.tight_layout()
    fig.savefig(FIG / "round4.png", dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    rocks()
    event()
    rings_and_seasons()
    hero()
    round2()
    round3()
    round4()
    print("figures written")
