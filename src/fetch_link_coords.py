"""Resolve coordinates of every wiki link target in the wreck loss sentences.

Writes data/derived/link_coords.parquet: target, resolved, lat, lon, type, dim.
Follows redirects. Targets without primary coordinates get NaN.
"""
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
DER = ROOT / "data" / "derived"
API = "https://en.wikipedia.org/w/api.php"
S = requests.Session()
S.headers["User-Agent"] = "lighthouse-research/0.1 (academic, non-commercial)"


def api(params):
    params = {**params, "format": "json", "formatversion": 2}
    for attempt in range(8):
        try:
            r = S.get(API, params=params, timeout=60)
        except requests.RequestException:
            time.sleep(5 * (attempt + 1))
            continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(5 * (attempt + 1))
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError("API kept failing")


def main():
    df = pd.read_parquet(DER / "wp_wrecks_parsed.parquet")
    targets = sorted({t for ls in df.links for t in ls.split("|") if t})
    out_path = DER / "link_coords.parquet"
    done = pd.read_parquet(out_path) if out_path.exists() else pd.DataFrame(columns=["target"])
    # first run used the default colimit (10 per batch), so most pages came back
    # without coordinates: refetch every target that has none
    done = done[done.lat.notna()] if "lat" in done else done
    todo = [t for t in targets if t not in set(done.target)]
    print(len(targets), "targets,", len(todo), "to fetch", flush=True)
    rows = []
    for i in range(0, len(todo), 50):
        batch = todo[i:i + 50]
        d = api({"action": "query", "prop": "coordinates", "coprop": "type|dim",
                 "coprimary": "primary", "colimit": "max", "redirects": 1, "titles": "|".join(batch)})
        q = d["query"]
        back = {}
        for k in ("normalized", "redirects"):
            for n in q.get(k, []):
                back.setdefault(n["to"], []).append(n["from"])

        def origins(title):
            out, stack = [], [title]
            while stack:
                t = stack.pop()
                out.append(t)
                stack += back.get(t, [])
            return out

        for p in q["pages"]:
            c = (p.get("coordinates") or [{}])[0]
            for o in origins(p["title"]):
                if o in batch:
                    rows.append(dict(target=o, resolved=p["title"], lat=c.get("lat"),
                                     lon=c.get("lon"), type=c.get("type"), dim=c.get("dim")))
        if (i // 50) % 40 == 0:
            print(f"{i + len(batch)}/{len(todo)}", flush=True)
            pd.concat([done, pd.DataFrame(rows)]).to_parquet(out_path, index=False)
        time.sleep(0.2)
    out = pd.concat([done, pd.DataFrame(rows)]).drop_duplicates("target")
    out.to_parquet(out_path, index=False)
    print(out.shape, "with coords", out.lat.notna().sum())


if __name__ == "__main__":
    main()
