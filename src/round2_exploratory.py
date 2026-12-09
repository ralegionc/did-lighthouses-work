"""Round 2 exploratory (written after the round 2 results; no verdicts).

X1  P1 restricted to hazards with at least one stranding before lighting
    (hazards with none add to observed but not to expected).
X2  P1 counting only strandings whose sentence does not name the light
    itself ("... Lightship", "... Lighthouse"), which can only appear after.
X3  X1 and X2 together.
X4  The same strandings-only statistic on the 13 round-1 rocks, so the two
    rounds are compared on the same footing.
Writes results/round2_exploratory.json.
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analysis import ROCKS  # noqa: E402
from exploratory import ROCK_EXCLUDE  # noqa: E402
from round2 import events, load, pooled  # noqa: E402
from round2_hazards import LIT  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
LIGHT_WORD = r"Light ?(?:ship|vessel|house|boat)|Lightship|Lightvessel|Lighthouse|\bLight\b"


def main():
    w, den = load()
    out = {}
    items = [(n, T, rx, ex) for n, T, rx, ex, _ in LIT]
    E = events(w, den, items)
    out["X1_pre_ge1"] = pooled(E[E.strand_pre > 0], "strand") | {"hazards": int((E.strand_pre > 0).sum())}
    w2 = w[~w.loss.str.contains(LIGHT_WORD, regex=True)]
    E2 = events(w2, den, items)
    out["X2_no_light_word"] = pooled(E2, "strand")
    out["X3_both"] = pooled(E2[E2.strand_pre > 0], "strand") | {"hazards": int((E2.strand_pre > 0).sum())}
    out["X3_both_no_goodwin"] = pooled(E2[(E2.strand_pre > 0) & (E2.hazard != "Goodwin Sands")], "strand")
    r1 = [(n, T, rx, "|".join(e for e in [ex, ROCK_EXCLUDE.get(n)] if e) or None) for n, T, rx, ex in ROCKS]
    R1 = events(w, den, r1)
    out["X4_round1_rocks"] = pooled(R1, "strand")
    out["X4_round1_rocks_pre_ge1"] = pooled(R1[R1.strand_pre > 0], "strand")
    R1b = events(w2, den, r1)
    out["X4_round1_rocks_no_light_word"] = pooled(R1b[R1b.strand_pre > 0], "strand")
    for k, v in out.items():
        print(k, {a: round(b, 3) if isinstance(b, float) else b for a, b in v.items()})
    (ROOT / "results" / "round2_exploratory.json").write_text(json.dumps(out, indent=2, default=float))


if __name__ == "__main__":
    main()
