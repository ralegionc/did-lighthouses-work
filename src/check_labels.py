"""K5: agreement between the regex loss type and hand labels.

  python src/check_labels.py sample   -> data/derived/k5_sample.csv (200 rows)
  python src/check_labels.py score    -> reads data/labels/k5_labels.csv
                                         (columns: id, label in strand/at_sea/drop)
Labels were written by Claude from the full entry text and are disclosed as such.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DER = ROOT / "data" / "derived"
AT_SEA = {"foundered", "collision", "fire", "missing"}


def regex_label(m):
    return "strand" if m == "stranding" else "at_sea" if m in AT_SEA else "drop"


def main(cmd):
    W = pd.read_parquet(DER / "wrecks_located.parquet")
    W = W[W.year.between(1750, 1913)].reset_index(drop=True)
    if cmd == "sample":
        s = W.sample(200, random_state=20261207).reset_index().rename(columns={"index": "id"})
        s["regex"] = s.mechanism.map(regex_label)
        s[["id", "year", "ship", "desc"]].to_csv(DER / "k5_sample.csv", index=False)
        s[["id", "regex"]].to_csv(DER / "k5_regex.csv", index=False)
        print("wrote", len(s))
        return
    lab = pd.read_csv(ROOT / "data" / "labels" / "k5_labels.csv")
    rg = pd.read_csv(DER / "k5_regex.csv")
    m = lab.merge(rg, on="id")
    agree = float((m.label == m.regex).mean())
    tab = pd.crosstab(m.label, m.regex).to_dict()
    res = dict(n=len(m), agreement=agree, crosstab=tab, verdict="pass" if agree >= 0.85 else "fail")
    (ROOT / "results" / "K5.json").write_text(json.dumps(res, indent=2))
    print(res)


if __name__ == "__main__":
    main(sys.argv[1])
