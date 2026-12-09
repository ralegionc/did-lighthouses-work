"""Download raw wikitext of every Wikipedia 'List of shipwrecks in ...' page.

Writes data/raw/wp_wrecks/pages/<title>.wiki and a manifest CSV.
Pages are fetched 50 at a time through the MediaWiki API.
"""
import csv
import re
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "wp_wrecks" / "pages"
OUT.mkdir(parents=True, exist_ok=True)
API = "https://en.wikipedia.org/w/api.php"
S = requests.Session()
S.headers["User-Agent"] = "lighthouse-research/0.1 (academic, non-commercial)"

FIRST, LAST = 1750, 1914


def api(params):
    params = {**params, "format": "json", "formatversion": 2}
    for attempt in range(8):
        r = S.get(API, params=params, timeout=60)
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(5 * (attempt + 1))
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError("API kept failing")


def list_titles():
    titles, cont = [], {}
    while True:
        d = api({"action": "query", "list": "allpages", "apprefix": "List of shipwrecks in ",
                 "apnamespace": 0, "aplimit": 500, "apfilterredir": "nonredirects", **cont})
        titles += [p["title"] for p in d["query"]["allpages"]]
        if "continue" not in d:
            return titles
        cont = d["continue"]


def page_year(title):
    m = re.search(r"\b(1[5-9]\d\d)\b", title)
    return int(m.group(1)) if m else None


def safe(title):
    return re.sub(r"[^\w\- ]", "_", title)


def main():
    titles = [t for t in list_titles() if page_year(t) and FIRST <= page_year(t) <= LAST]
    print(len(titles), "pages in range", flush=True)
    todo = [t for t in titles if not (OUT / f"{safe(t)}.wiki").exists()]
    for i in range(0, len(todo), 50):
        batch = todo[i:i + 50]
        d = api({"action": "query", "prop": "revisions", "rvprop": "content|ids",
                 "rvslots": "main", "titles": "|".join(batch)})
        for p in d["query"]["pages"]:
            if "revisions" not in p:
                continue
            text = p["revisions"][0]["slots"]["main"]["content"]
            (OUT / f"{safe(p['title'])}.wiki").write_text(text, encoding="utf-8")
        print(f"{i + len(batch)}/{len(todo)}", flush=True)
        time.sleep(1)
    with open(OUT.parent / "manifest.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["title", "file", "year"])
        for t in titles:
            w.writerow([t, f"{safe(t)}.wiki", page_year(t)])


if __name__ == "__main__":
    sys.exit(main())
