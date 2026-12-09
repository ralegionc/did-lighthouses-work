"""README figures in one visual style: animated hero map, four-round summary,
landmark effect, social preview. Run after the analysis scripts.

    python src/story.py
"""
import json
import sys
from io import BytesIO
from pathlib import Path

import geopandas as gpd
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator
from PIL import Image
from shapely.geometry import box

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_panel import load_sites, load_wrecks  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
RES = ROOT / "results"

# ------------------------------------------------------------------ palette
NIGHT = "#0b1220"      # background
PANEL = "#111a2e"      # card / land shade
COAST = "#3a4a6b"
INK = "#e8ebf2"
MUTED = "#8c96ab"
FAINT = "#2a3550"
LAMP = "#ffc94d"
WRECK = "#ff5a5f"
SEA = "#5aa9ff"
PLACEBO = "#9aa3b5"
SERIF = ["Georgia", "DejaVu Serif"]
SANS = ["Segoe UI", "DejaVu Sans"]


def theme():
    mpl.rcParams.update({
        "figure.facecolor": NIGHT, "axes.facecolor": NIGHT, "savefig.facecolor": NIGHT,
        "text.color": INK, "axes.labelcolor": MUTED, "axes.edgecolor": FAINT,
        "xtick.color": MUTED, "ytick.color": INK, "font.family": "sans-serif", "font.sans-serif": SANS,
        "font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
        "axes.spines.left": False, "axes.titlelocation": "left", "legend.frameon": False,
    })


def pct_axis(ax, ticks=(0.25, 0.5, 1, 2, 4), axis="x"):
    """Log-scaled rate ratio axis labelled as % change."""
    lab = lambda v, _: "no change" if abs(v - 1) < 1e-9 else f"{(v - 1) * 100:+.0f}%"
    a = ax.xaxis if axis == "x" else ax.yaxis
    (ax.set_xscale if axis == "x" else ax.set_yscale)("log")
    a.set_major_locator(FixedLocator(list(ticks)))
    a.set_minor_locator(NullLocator())
    a.set_major_formatter(FuncFormatter(lab))


def heading(fig, title, sub=None, x=0.03, y=0.95):
    fig.text(x, y, title, fontsize=19, family=SERIF, color=INK, va="top")
    if sub:
        fig.text(x, y - 0.075, sub, fontsize=11, color=MUTED, va="top", linespacing=1.4)


def forest(rows, title, sub, fname, xlabel, ticks=(0.25, 0.5, 1, 2, 4), xlim=(0.18, 6), height=None,
           top=0.78):
    """rows: (label, est dict with irr/lo/hi, colour, filled, group heading or None)."""
    theme()
    n = len(rows)
    fig = plt.figure(figsize=(10.5, height or 1.4 + 0.48 * n))
    ax = fig.add_axes([0.40, 0.12, 0.55, top - 0.12])
    y = 0
    yt, yl = [], []
    for lab, e, col, filled, group in rows:
        if group:
            if y > 0:
                y += 0.45
            ax.text(-0.72, y - 0.15, group, transform=ax.get_yaxis_transform(), fontsize=10.5, color=MUTED,
                    family=SERIF, style="italic", va="bottom")
            y += 0.55
        ax.plot([e["lo"], e["hi"]], [y, y], color=col, lw=2.2, alpha=0.85, solid_capstyle="round")
        ax.scatter([e["irr"]], [y], s=70, color=col if filled else NIGHT, edgecolors=col, linewidths=1.8, zorder=3)
        pc = (e["irr"] - 1) * 100
        ax.text(min(e["hi"], xlim[1] / 1.25) * 1.07, y, "0%" if abs(pc) < 0.5 else f"{pc:+.0f}%", va="center",
                fontsize=10, color=col, bbox=dict(facecolor=NIGHT, edgecolor="none", pad=1.5), zorder=4)
        yt.append(y)
        yl.append(lab)
        y += 1
    ax.axvline(1, color=MUTED, lw=0.9, alpha=0.6)
    ax.set_yticks(yt, yl)
    ax.tick_params(axis="y", length=0, labelsize=10.5)
    ax.set_ylim(y - 0.4, -0.8)
    pct_axis(ax, ticks)
    ax.set_xlim(*xlim)
    ax.grid(axis="x", color=FAINT, lw=0.6)
    ax.set_axisbelow(True)
    ax.set_xlabel(xlabel, fontsize=10)
    heading(fig, title, sub, y=0.97)
    fig.savefig(FIG / fname, dpi=160)
    plt.close(fig)


# ------------------------------------------------------------------ hero
def coast():
    g = gpd.read_file(f"zip://{ROOT / 'data/raw/coast/ne_10m_admin_0_countries.zip'}")
    g = g[g.ADM0_A3.isin(["GBR", "IRL", "IMN", "GGY", "JEY"])]
    return g.clip(box(-11.5, 49.0, 2.6, 61.5)).to_crs(3035)


def map_axes(fig, rect, land):
    ax = fig.add_axes(rect)
    ax.set_facecolor(NIGHT)
    land.plot(ax=ax, color=PANEL, edgecolor=COAST, linewidth=0.4)
    x0, y0, x1, y1 = land.total_bounds
    ax.set_xlim(x0 - 2e4, x1 + 2e4)
    ax.set_ylim(y0 - 1e4, y1 + 1e4)
    ax.set_aspect("equal")
    ax.axis("off")
    return ax


def draw_year(ax, S, W, y, fade=4, rings=True):
    arts = []
    for k in range(fade):
        w = W[(W.mech == "strand") & (W.year == y - k)]
        arts.append(ax.scatter(w.x, w.y, s=5, color=WRECK, alpha=0.65 * (1 - k / fade), linewidths=0))
    lit = S[S.first_lit <= y]
    for sz, a in [(150, 0.06), (55, 0.14), (16, 0.45)]:
        arts.append(ax.scatter(lit.x, lit.y, s=sz, color=LAMP, alpha=a, linewidths=0))
    arts.append(ax.scatter(lit.x, lit.y, s=3, color="#fff4d0", linewidths=0))
    for k in range(4 if rings else 0):
        new = S[S.first_lit == y - k]
        if len(new):
            arts.append(ax.scatter(new.x, new.y, s=60 + 140 * k, facecolors="none", edgecolors=LAMP,
                                   linewidths=1.1, alpha=0.9 * (1 - k / 4)))
    return arts, len(lit)


def hero_gif(y0=1765, y1=1898, hold=24, ms=110):
    theme()
    S, W = load_sites(), load_wrecks()
    land = coast()
    fig = plt.figure(figsize=(6.4, 7.6), dpi=110)
    ax = map_axes(fig, [0.0, 0.0, 1.0, 0.86], land)
    fig.text(0.05, 0.965, "The lighting of the coast", family=SERIF, fontsize=17, color=INK, va="top")
    sub = fig.text(0.05, 0.915, "Gold: lights as they are first lit.  Red: strandings that year.",
                   fontsize=9.5, color=MUTED, va="top")
    yr = fig.text(0.05, 0.84, "", family=SERIF, fontsize=34, color=LAMP, ha="left", va="top")
    cnt = fig.text(0.055, 0.765, "", fontsize=9.5, color=MUTED, ha="left", va="top", linespacing=1.5)
    frames = []
    for y in list(range(y0, y1 + 1)):
        arts, n = draw_year(ax, S, W, y)
        ns = int(((W.mech == "strand") & (W.year == y)).sum())
        yr.set_text(str(y))
        cnt.set_text(f"{n} lights lit\n{ns} strandings")
        buf = BytesIO()
        fig.savefig(buf, format="png", dpi=110)
        frames.append(Image.open(buf).convert("RGB"))
        for a in arts:
            a.remove()
    # closing frame: every stranding 1765-1898 at once
    st = W[(W.mech == "strand") & W.year.between(y0, y1)]
    arts = [ax.scatter(st.x, st.y, s=2.5, color=WRECK, alpha=0.22, linewidths=0)]
    a2, n = draw_year(ax, S, W.iloc[:0], y1, rings=False)
    sub.set_text("Gold: every light lit by 1898.  Red: every stranding placed, 1765-1898.")
    yr.set_text(f"{y0}-{y1}")
    yr.set_fontsize(26)
    cnt.set_text(f"{n} lights\n{len(st):,} strandings, all years")
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=110)
    final = Image.open(buf).convert("RGB")
    for t in fig.texts:
        t.set_visible(False)
    fig.savefig(FIG / "hero_map_clean.png", dpi=110)
    plt.close(fig)
    pal = final.quantize(colors=128, method=Image.Quantize.MEDIANCUT)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    q += [q[-1]] * 6 + [final.quantize(palette=pal, dither=Image.Dither.NONE)] * hold
    q[0].save(FIG / "hero_lighting.gif", save_all=True, append_images=q[1:], duration=ms, loop=0,
              optimize=True, disposal=1)
    final.save(FIG / "hero_lighting_all.png")
    print("gif MB", round((FIG / "hero_lighting.gif").stat().st_size / 1e6, 2), "frames", len(q))


def load(name):
    return json.loads((RES / name).read_text())


def as_irr(d):
    return dict(irr=d.get("irr", d.get("ratio")), lo=d["lo"], hi=d["hi"])


# ------------------------------------------------------------------ summary
def summary():
    r1, r2, r3, r4 = load("round1.json"), load("round2.json"), load("round3.json"), load("round4.json")
    rows = [
        ("Near new lights, vs losses at sea  (round 1)", as_irr(r1["H1"]), WRECK, True,
         "Did strandings fall once a light was lit?"),
        ("On 40 newly lit rocks and sandbanks  (round 2)", as_irr(r2["P1"]), WRECK, True, None),
        ("Same hazards, stricter statistics  (round 3)", as_irr(r3["R6"]["all"]), WRECK, True, None),
        ("On lit Irish hazards, Ireland's own records  (round 3)", as_irr(r3["R1"]), WRECK, True, None),
        ("Summer months, wrecks no earlier round used  (round 4)", as_irr(r4["D2"]), WRECK, True, None),
        ("Off 40 newly lit hazards  (round 2)", as_irr(r2["P3"]), SEA, True,
         "Were ships lost at sea now reported \"off\" the light?"),
        ("Same, stricter statistics  (round 3)", as_irr(r3["R6"]["at_sea_all"]), SEA, True, None),
        ("Hazards never lit, Britain", as_irr(r3["K2"]), PLACEBO, True, "Checks that should show nothing"),
        ("Hazards never lit, Ireland", as_irr(r3["K1"]), PLACEBO, True, None),
        ("After a lifeboat station opens", as_irr(r3["R4"]["strandings"]), PLACEBO, True, None),
    ]
    forest(rows, "Four rounds, one answer",
           "Change in the 15 years after first lighting, against the trend or against places not yet lit.\n"
           "Dots are estimates, lines are 95% intervals. Every test was written down before it was run.",
           "summary.png", "change after first lighting", height=7.4, top=0.80)


# ------------------------------------------------------------------ landmark
def rich(ax, x, y, parts, size=11.5):
    """Draw text made of (string, colour) parts on one line."""
    t = ax.text(x, y, parts[0][0], color=parts[0][1], fontsize=size, transform=ax.transAxes, va="baseline")
    for s, c in parts[1:]:
        t = ax.annotate(s, xy=(1, 0), xycoords=t, va="bottom", color=c, fontsize=size)
    return t


def landmark():
    theme()
    r2 = load("round2.json")
    fig = plt.figure(figsize=(12, 6.2))
    heading(fig, "The light became a landmark",
            "After a hazard was lit, ships lost at sea nearby were described as lost \"off\" it.\n"
            "Counting every mention of a rock makes it look more dangerous once it has a light, not less.", y=0.965)
    ax = fig.add_axes([0.03, 0.06, 0.55, 0.70])
    ax.axis("off")
    ax.text(0, 0.98, "Tuskar Rock, Wexford: lit 1815", family=SERIF, fontsize=14, color=LAMP, transform=ax.transAxes,
            va="top")
    before = [("1804", [("The sloop ", INK), ("struck the Tuskar Rock", WRECK), (" and was wrecked", INK)]),
              ("1807", [("The ship ", INK), ("struck the Tuskar Rock", WRECK), (" and was severely damaged", INK)]),
              ("1812", [("The ship ", INK), ("was wrecked on the Tuskar Rock", WRECK)])]
    after = [("1818", [("The brig was run down and sunk ", INK), ("off the Tuskar Rock", SEA)]),
             ("1822", [("The ship foundered in the Irish Sea ", INK), ("off the Tuskar Rock", SEA)]),
             ("1826", [("The ship was run down and sunk ", INK), ("off the Tuskar Rock", SEA)])]
    y = 0.84
    ax.text(0, y, "BEFORE THE LIGHT", fontsize=9.5, color=MUTED, transform=ax.transAxes)
    y -= 0.085
    for yr, parts in before:
        ax.text(0, y, yr, fontsize=11.5, color=MUTED, transform=ax.transAxes, family=SERIF)
        rich(ax, 0.075, y, parts)
        y -= 0.085
    y -= 0.05
    ax.text(0, y, "AFTER THE LIGHT", fontsize=9.5, color=MUTED, transform=ax.transAxes)
    y -= 0.085
    for yr, parts in after:
        ax.text(0, y, yr, fontsize=11.5, color=MUTED, transform=ax.transAxes, family=SERIF)
        rich(ax, 0.075, y, parts)
        y -= 0.085
    ax.text(0, 0.0, "Entries from Wikipedia's lists of shipwrecks (CC BY-SA), lightly shortened.", fontsize=8.5,
            color=MUTED, transform=ax.transAxes)
    # right: counts over 40 hazards
    bx = fig.add_axes([0.66, 0.16, 0.30, 0.52])
    p1, p3 = r2["P1"], r2["P3"]
    rows = [("Strandings on the hazard", p1, WRECK), ("Losses at sea off it", p3, SEA)]
    for i, (lab, d, col) in enumerate(rows):
        yy = 1 - i
        bx.barh(yy + 0.17, d["expected_post"], height=0.3, color="none", edgecolor=col, linewidth=1.4, hatch="////",
                alpha=0.6)
        bx.barh(yy - 0.17, d["post"], height=0.3, color=col)
        bx.text(d["expected_post"] + 6, yy + 0.17, f"{d['expected_post']:.0f} expected", va="center", fontsize=9.5,
                color=MUTED)
        bx.text(d["post"] + 6, yy - 0.17, f"{d['post']} seen", va="center", fontsize=9.5, color=col)
        bx.text(0, yy + 0.42, lab, fontsize=11, color=INK)
    bx.set_xlim(0, 400)
    bx.set_ylim(-0.6, 1.75)
    bx.axis("off")
    fig.text(0.66, 0.74, "40 rocks and sandbanks lit 1788-1895", family=SERIF, fontsize=13, color=LAMP)
    fig.text(0.66, 0.705, "15 years after lighting, against the national trend", fontsize=9.5, color=MUTED)
    fig.text(0.66, 0.08, f"Strandings {(p1['ratio'] - 1) * 100:+.0f}% (95% CI {(p1['lo'] - 1) * 100:+.0f}% to "
                         f"{(p1['hi'] - 1) * 100:+.0f}%).\nReported off it {p3['ratio']:.1f}x "
                         f"(CI {p3['lo']:.1f} to {p3['hi']:.1f}).", fontsize=9.5, color=MUTED, linespacing=1.5)
    fig.savefig(FIG / "landmark.png", dpi=160)
    plt.close(fig)


# ------------------------------------------------------------------ social preview
def social():
    theme()
    img = Image.open(FIG / "hero_map_clean.png")
    w, h = img.size
    img = img.crop((int(w * 0.1), int(h * 0.12), w, h))
    fig = plt.figure(figsize=(12.8, 6.4), dpi=100)
    ax = fig.add_axes([0.50, 0.02, 0.48, 0.96])
    ax.imshow(img)
    ax.axis("off")
    fig.text(0.05, 0.80, "Did Lighthouses Work?", family=SERIF, fontsize=44, color=INK, va="top")
    fig.text(0.05, 0.64, "Britain and Ireland, 1765-1898", fontsize=20, color=LAMP, va="top")
    fig.text(0.05, 0.52, "194,839 shipwreck records, 318 light stations,\nfour pre-registered rounds of tests.",
             fontsize=16, color=MUTED, va="top", linespacing=1.5)
    fig.text(0.05, 0.25, "Strandings did not fall.\nThe way wrecks were reported did.", fontsize=19, color=INK,
             va="top", family=SERIF, linespacing=1.4)
    fig.savefig(FIG / "social_preview.png", dpi=100)
    plt.close(fig)


if __name__ == "__main__":
    args = set(sys.argv[1:]) or {"hero", "summary", "landmark", "social"}
    if "hero" in args:
        hero_gif()
    if "summary" in args:
        summary()
    if "landmark" in args:
        landmark()
    if "social" in args:
        social()
