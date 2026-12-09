"""Positions for round 3 placebo hazards (Wikipedia API coordinates)."""
import json
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
API = "https://en.wikipedia.org/w/api.php"
UA = {"User-Agent": "did-lighthouses-work research script"}
TITLES = {
    "Clogher Head": "Clogher Head", "Bray Head": "Bray Head", "Lambay Island": "Lambay Island",
    "Carnsore Point": "Carnsore Point", "Malin Head": "Malin Head", "Achill Head": "Achill Head",
    "Kerry Head": "Kerry Head", "Helvick Head": "Helvick Head", "Power Head": "Power Head",
    "Cahore Point": "Cahore Point", "Crow Head": "Crow Head", "Toe Head": "Toe Head",
    "Ballyshannon Bar": "Ballyshannon", "Wexford Bar": "Wexford Harbour", "Splaugh Rock": "Splaugh Rock",
    "Manacles": "The Manacles", "Doom Bar": "Doom Bar", "Black Middens": "Black Middens",
    "Brisons": "Brisons", "Runnelstone": "Runnel Stone", "Kimmeridge Ledges": "Kimmeridge Bay",
    "Chesil Beach": "Chesil Beach", "Mixon": "Selsey Bill", "Hoyle Bank": "Hoyle Bank",
    "Burbo Bank": "Burbo Bank", "Herd Sand": "Herd Sand", "Haisborough Sands": "Haisborough Sands",
    "Scroby Sands": "Scroby Sands", "Gilstone": "Gilstone Rock", "Crim Rocks": "Crim Rocks",
    "Carr Rocks": "Carr Rocks", "Rattray Briggs": "Rattray Head", "Stags (Lizard)": "Lizard Point, Cornwall",
}


def main():
    r = requests.post(API, data=dict(action="query", titles="|".join(TITLES.values()), prop="coordinates",
                                     colimit="max", redirects=1, format="json", formatversion=2),
                      headers=UA, timeout=60).json()
    norm = {n["from"]: n["to"] for n in r["query"].get("normalized", []) + r["query"].get("redirects", [])}
    co = {p["title"]: (p["coordinates"][0]["lat"], p["coordinates"][0]["lon"])
          for p in r["query"]["pages"] if p.get("coordinates")}
    out = {}
    for k, t in TITLES.items():
        tt = norm.get(norm.get(t, t), norm.get(t, t))
        out[k] = co.get(tt)
    (ROOT / "data/derived/round3_placebo_xy.json").write_text(json.dumps(out, indent=1))
    print({k: v for k, v in out.items() if v is None})


if __name__ == "__main__":
    main()
