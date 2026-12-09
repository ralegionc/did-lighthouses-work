"""Round-by-round figures, in the same style as the README story figures (src/story.py).

    python src/figures.py
"""
import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from story import (FAINT, FIG, INK, LAMP, MUTED, NIGHT, PLACEBO, RES, SEA, SERIF, WRECK,  # noqa: E402
                   as_irr, forest, heading, load, pct_axis, theme)

FIG.mkdir(exist_ok=True)
OPEN = "Filled dots were registered before the data were seen; open dots were added afterwards."


def dot(ax, x, e, col, filled=True, dx=0.0):
    ax.plot([x + dx, x + dx], [e["lo"], e["hi"]], color=col, lw=2.2, alpha=0.85, solid_capstyle="round")
    ax.scatter([x + dx], [e["irr"]], s=60, color=col if filled else NIGHT, edgecolors=col, linewidths=1.8,
               zorder=3)


def tidy_y(ax, ticks=(0.5, 0.75, 1, 1.5, 2)):
    pct_axis(ax, ticks, axis="y")
    ax.axhline(1, color=MUTED, lw=0.9, alpha=0.6)
    ax.grid(axis="y", color=FAINT, lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)


def event():
    theme()
    r1 = load("round1.json")
    b, a = r1["K1"]["bins"], r1["event_atsea"]
    order = [("m15", -13), ("m10", -8), ("ref", -3), ("p1", 3), ("p6", 8), ("p11", 13)]
    fig = plt.figure(figsize=(10, 5.6))
    ax = fig.add_axes([0.08, 0.14, 0.88, 0.58])
    for src, col, dx in [(b, WRECK, -0.45), (a, SEA, 0.45)]:
        xs, ys = [], []
        for k, x in order:
            e = dict(irr=1, lo=1, hi=1) if k == "ref" else src[k]
            dot(ax, x, e, col, dx=dx)
            xs.append(x + dx)
            ys.append(e["irr"])
        ax.plot(xs, ys, color=col, lw=0.8, alpha=0.4)
    ax.axvline(0, color=LAMP, lw=1.2, alpha=0.7)
    ax.text(0.3, 1.70, "light first lit", color=LAMP, fontsize=10)
    ax.text(-14.5, 1.70, "strandings, relative to losses at sea", color=WRECK, fontsize=10.5)
    ax.text(-14.5, 1.60, "losses at sea", color=SEA, fontsize=10.5)
    tidy_y(ax, (0.6, 0.8, 1, 1.25, 1.5))
    ax.set_ylim(0.55, 1.8)
    ax.set_xticks([-13, -8, -3, 3, 8, 13], ["15-11\nbefore", "10-6\nbefore", "5-1 before\n(baseline)",
                                            "1-5\nafter", "6-10\nafter", "11-15\nafter"])
    ax.tick_params(axis="x", length=0)
    ax.spines["bottom"].set_visible(False)
    ax.set_xlabel("years from first lighting", fontsize=10)
    heading(fig, "Nothing changed when the light came on",
            "Within 10 km of 292 lights, compared with places not yet lit. Before lighting the two\n"
            "lines are flat, as they should be; after lighting they stay flat.", y=0.965)
    fig.savefig(FIG / "event_study.png", dpi=160)
    plt.close(fig)


def rings_and_seasons():
    theme()
    r1 = load("round1.json")
    r, s = r1["H3"]["rings"], r1["H2"]
    fig = plt.figure(figsize=(10, 5.2))
    heading(fig, "Not closer to the light, not in the long winter nights",
            "Strandings relative to losses at sea, 15 years after lighting vs before.", y=0.96)
    for k, (rect, items, title) in enumerate([
        ([0.08, 0.15, 0.40, 0.58], [("0-5 km", r["0-5"]), ("5-15 km", r["5-15"]), ("15-30 km", r["15-30"])],
         "Distance from the light"),
        ([0.58, 0.15, 0.38, 0.58], [("Oct-Mar\nlong nights", s["winter"]), ("Apr-Sep\nshort nights", s["summer"])],
         "Season")]):
        ax = fig.add_axes(rect)
        for i, (lab, e) in enumerate(items):
            dot(ax, i, e, WRECK)
            ax.text(i + 0.12, e["irr"], f"{(e['irr'] - 1) * 100:+.0f}%", color=WRECK, va="center", fontsize=10)
        ax.set_xticks(range(len(items)), [i[0] for i in items])
        ax.set_xlim(-0.5, len(items) - 0.5)
        ax.tick_params(axis="x", length=0)
        ax.spines["bottom"].set_visible(False)
        tidy_y(ax, (0.75, 1, 1.25))
        ax.set_ylim(0.68, 1.45)
        ax.set_title(title, fontsize=12, family=SERIF, color=INK, pad=10)
    fig.savefig(FIG / "rings_seasons.png", dpi=160)
    plt.close(fig)


def rocks():
    """Registered K0 (all mentions) beside the post-hoc split (on vs off the rock)."""
    theme()
    EX = load("exploratory.json")["E1_rocks"]
    k0 = load("round1.json")["K0"]
    T = pd.DataFrame(EX["table"])
    T = T[T.groupby("rock")[["strand", "at_sea"]].transform("sum").sum(axis=1) > 0]
    order = T.drop_duplicates("rock").sort_values("T")
    get = lambda r, post, col: int(T[(T.rock == r) & (T.post == post)][col].sum())
    fig = plt.figure(figsize=(10.5, 6.6))
    ax = fig.add_axes([0.22, 0.08, 0.74, 0.62])
    for i, r in enumerate(order.rock):
        for post, dy in [(0, -0.18), (1, 0.18)]:
            st, se = get(r, post, "strand"), get(r, post, "at_sea")
            ax.barh(i + dy, -st, height=0.32, color=WRECK, alpha=1 if post else 0.35)
            ax.barh(i + dy, se, height=0.32, color=SEA, alpha=1 if post else 0.35)
    ax.axvline(0, color=MUTED, lw=0.8)
    ax.set_yticks(range(len(order)), [f"{r}  ({t})" for r, t in zip(order.rock, order["T"])])
    ax.invert_yaxis()
    ax.tick_params(length=0)
    lim = max(abs(ax.get_xlim()[0]), ax.get_xlim()[1])
    ax.set_xlim(-lim, lim)
    ax.set_xticks(ax.get_xticks(), [str(abs(int(v))) for v in ax.get_xticks()])
    ax.set_xlim(-lim, lim)
    ax.spines["bottom"].set_visible(False)
    ax.grid(axis="x", color=FAINT, lw=0.6)
    ax.set_axisbelow(True)
    ax.text(0.01, 1.02, "<- wrecked ON the rock", color=WRECK, transform=ax.transAxes, fontsize=10.5)
    ax.text(0.99, 1.02, "lost at sea OFF the rock ->", color=SEA, transform=ax.transAxes, ha="right",
            fontsize=10.5)
    ax.text(0.99, 0.03, "faint: 15 years before lighting\nsolid: 15 years after", color=MUTED,
            transform=ax.transAxes, ha="right", fontsize=9.5,
            bbox=dict(facecolor=NIGHT, edgecolor="none", pad=2))
    tot = {k: {int(a): b for a, b in v.items()} for k, v in EX["totals"].items()}
    heading(fig, "Rock towers: fewer wrecks on the rock, more reported off it",
            f"{len(order)} of 13 rock towers had a wreck named. On the rock: {tot['strand'][0]} before, "
            f"{tot['strand'][1]} after. Off it: {tot['at_sea'][0]} before, {tot['at_sea'][1]} after.\n"
            f"This split was chosen after the registered check (every mention of the rock, "
            f"{(k0['ratio'] - 1) * 100:+.0f}%) failed, so it is exploratory.\n"
            "Round 2 tried it on 40 new hazards and the drop on the rock mostly went away.",
            y=0.965)
    fig.savefig(FIG / "rock_lights.png", dpi=160)
    plt.close(fig)


def round2():
    r2, x2 = load("round2.json"), load("round2_exploratory.json")
    rows = [
        ("All 40 newly lit hazards", as_irr(r2["P1"]), WRECK, True, "Strandings naming the hazard"),
        ("27 rock and island towers", as_irr(r2["C4"]["tower"]), WRECK, True, None),
        ("13 sandbanks with lightships", as_irr(r2["C4"]["lightship"]), WRECK, True, None),
        ("Leaving out the Goodwin Sands", as_irr(r2["C3"]), WRECK, True, None),
        ("Cleaned hazard list", as_irr(x2["X3_both"]), WRECK, False, None),
        ("Round 1's 13 rocks, same measure", as_irr(x2["X4_round1_rocks"]), WRECK, False, None),
        ("All 40 newly lit hazards", as_irr(r2["P3"]), SEA, True, "Losses at sea placed \"off\" the hazard"),
        ("5 hazards that were never lit", as_irr(r2["C1"]), PLACEBO, True, "Check that should show nothing"),
    ]
    forest(rows, "Round 2: lights did not clear their own hazards",
           "15 years after lighting vs the national trend.\n" + OPEN,
           "round2_hazards.png", "change after first lighting", xlim=(0.18, 6), height=6.6)


def round3():
    r, x = load("round3.json"), load("round3_exploratory.json")
    rows = [
        ("Wrecked on 21 lit hazards", as_irr(r["R1"]), WRECK, True, "Ireland's own wreck records"),
        ("Lost at sea off them", as_irr(r["R2"]), SEA, True, None),
        ("15 hazards never lit", as_irr(r["K1"]), PLACEBO, True, None),
        ("Wrecked on round 2's 40 hazards", as_irr(r["R6"]["all"]), WRECK, True, "Britain, stricter statistics"),
        ("Lost at sea off them", as_irr(r["R6"]["at_sea_all"]), SEA, True, None),
        ("13 hazards never lit", as_irr(r["K2"]), PLACEBO, True, None),
        ("Long-night months", as_irr(r["R3"]["long"]), WRECK, True, "Groundings within 10 km, by darkness"),
        ("Short-night months", as_irr(r["R3"]["short"]), WRECK, True, None),
        ("Short nights, not vs losses at sea", as_irr(x["Y1_navigational"]["strand_short"]), WRECK, False, None),
        ("Driven ashore, short nights", as_irr(x["Y2_driven_ashore"]["strand_short"]), WRECK, False, None),
        ("After a lifeboat station opens", as_irr(r["R4"]["strandings"]), PLACEBO, True,
         "Did lifeboats change reporting?"),
    ]
    forest(rows, "Round 3: a second source agrees; one surprise in summer",
           "After first lighting vs before, against trend or controls.\n" + OPEN,
           "round3.png", "change after first lighting", xlim=(0.2, 7), height=8.4, top=0.82)


def round4():
    r, r3 = load("round4.json"), load("round3_exploratory.json")
    nb = r["navigational_all_bins"]
    rows = [
        ("Round 3's summer drop (data already seen)", as_irr(r3["Y1_navigational"]["strand_short"]), MUTED, False,
         "What round 4 set out to repeat"),
        ("Short nights, under 10 h", as_irr(nb["short"]), WRECK, True, "8,011 wrecks no earlier round used"),
        ("Medium nights, 10-14 h", as_irr(nb["mid"]), WRECK, True, None),
        ("Long nights, 14 h or more", as_irr(nb["long"]), WRECK, True, None),
        ("Driven ashore, short nights", as_irr(r["G1"]), PLACEBO, True, "Checks"),
        ("Lost at sea, short nights", as_irr(r["G2"]), PLACEBO, True, None),
        ("Fake lighting dates 20 years early", as_irr(r["G3"]["D2"]), PLACEBO, True, None),
        ("Lights 30 m or taller", as_irr(r["S2"]["focal_30m_plus"]), WRECK, False, "Does a taller tower help more?"),
        ("Lights under 30 m", as_irr(r["S2"]["focal_under_30m"]), WRECK, False, None),
    ]
    forest(rows, "Round 4: the summer drop did not come back",
           "Navigational groundings within 10 km, 15 years after lighting vs before, vs places not yet lit.\n" + OPEN,
           "round4.png", "change after first lighting", ticks=(0.25, 0.5, 1, 2, 4, 8), xlim=(0.15, 12), height=7.4,
           top=0.79)


if __name__ == "__main__":
    rocks()
    event()
    rings_and_seasons()
    round2()
    round3()
    round4()
    print("figures written")
