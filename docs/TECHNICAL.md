# Did Lighthouses Work?: technical write-up

For a plain-language introduction, start with the [README](../README.md).

Between 1765 and 1898 more than two hundred lighthouses were lit for the
first time around Britain and Ireland. Did ships stop running aground near
them?

<p align="center"><img src="../figures/hero_lighting.gif" width="520" alt="Map of Britain and Ireland, 1765 to 1898: lights switch on in gold, each year's strandings flicker in red"></p>

## The answer

1. **Strandings did not fall.** Near a newly lit light, on the rock it
   marked, and in Ireland's own independent records, wrecks went on at
   about the rate the trend predicted.
2. **Reporting changed instead.** Once a hazard had a light, ships lost at
   sea nearby were described as lost "off" it, about twice as often.
3. **One promising exception did not survive.** A drop in summer
   groundings in round 3 vanished when it was retested on 8,011 wrecks no
   earlier round had used.

Each round's tests were written down, and the file's hash logged, before
its results were estimated. Tests added afterwards are marked as
exploratory.

![Four rounds, one answer](../figures/summary.png)

## Contents

* [What was done](#what-was-done)
* [The light became a landmark](#the-light-became-a-landmark)
* [Four rounds](#four-rounds)
* [What the data are](#what-the-data-are)
* [What this cannot show](#what-this-cannot-show)
* [Run it yourself](#run-it-yourself)
* Full results, every test and verdict: [ROUNDS.md](../ROUNDS.md)

## What was done

Wikipedia's "List of shipwrecks in ..." pages hold 194,839 entries for
1750-1914, mostly drawn from Lloyd's List and The Times. Each entry says
where a ship was lost and how: "driven ashore at Deal", "struck the Tuskar
Rock", "foundered off Lundy". This project places 42,874 of them on the
coasts of Britain, Ireland, Man and the Channel Islands, and lines them up
with the year each of 318 light stations was first lit.

The core comparison is simple. A light shows where the coast is, so it
should cut **strandings** (running aground) but not **losses at sea**
(foundering, collisions, fire). If both move together, the cause is more
likely traffic or record-keeping than the light. Each newly lit place is
compared with places that were not yet lit, over the 15 years either side.

## The light became a landmark

The first round's check on famous rock towers failed in an odd way: after
lighting, the rocks were named in *more* wreck reports, not fewer. Reading
the entries showed why.

![The light became a landmark](../figures/landmark.png)

Before a light, a rock appears in the lists almost only when a ship hits
it. After, the tower becomes the reference point reporters use for any loss
nearby. Counting every mention of a rock makes it look more dangerous once
it is lit. This artefact is the one result that held up in every round.

## Four rounds

| Round | Question | Answer |
|---|---|---|
| 1 | Did strandings fall within 10 km of a new light, compared with losses at sea? | No: +1% (95% CI -14% to +17%). Flat before and after. |
| 2 | Did lights clear the 40 rocks and sandbanks they marked? | No: -6% (-23% to +15%). Losses "off" the hazard doubled. |
| 3 | Does Ireland's own wreck inventory agree? Are lifeboats or darkness the story? | Ireland agrees but is thin: -15% (-54% to +57%). Lifeboats no. Summer groundings fell 47%. |
| 4 | Does that summer drop hold on wrecks no earlier round used? | No: +12% (-66% to +269%). |

<details>
<summary>Round 1 figures: around each light</summary>

![Nothing changed when the light came on](../figures/event_study.png)

![Distance and season](../figures/rings_seasons.png)

![Rock towers](../figures/rock_lights.png)

</details>

<details>
<summary>Round 2 figure: the hazards themselves</summary>

![Round 2](../figures/round2_hazards.png)

</details>

<details>
<summary>Round 3 figure: Ireland, lifeboats and darkness</summary>

![Round 3](../figures/round3.png)

</details>

<details>
<summary>Round 4 figure: the held-out retest</summary>

![Round 4](../figures/round4.png)

</details>

Every test, rule and verdict is in [ROUNDS.md](../ROUNDS.md). By the
pre-registered rules round 1's verdicts are formally void, because its
known-answer check (the rock towers) failed; that failure is what led to
the landmark finding above.

## What the data are

| What | Source | Notes |
|---|---|---|
| Wrecks | Wikipedia "List of shipwrecks in ..." pages, 1750-1914 (1,028 pages) | 194,839 entries; 42,874 placed on the coasts of Britain, Ireland, Man and the Channel Islands |
| Wreck place | first linked place in the loss sentence with Wikipedia coordinates | ships, counties, rivers, estuaries and big islands skipped; within 10 km of the coast. Round 4 adds 8,011 placed from plain-text names |
| Loss type | regex on the loss sentence | strand: ashore, aground, struck, wrecked on; at sea: foundered, sank, capsized, collision, fire |
| Lights | Russ Rowlett's Lighthouse Directory | first-lit = "station established" year, else tower year; coordinates from map links or Wikidata by ARLHS number; lights within 2 km merged |
| Second source | Ireland's Wreck Inventory (National Monuments Service, CC BY 4.0) | 13,035 records; used for location checks and round 3 |
| Lifeboats | Wikipedia station pages | opening years, round 3 control |
| Coast | Natural Earth 1:10m | |

## What this cannot show

* The lists are only as complete as the newspapers and editors behind them.
  Coverage grows over time and is thin before 1800 and after 1880.
* A wreck's place is the nearest named town or headland, often where it was
  reported from. That blurs anything finer than a few kilometres, so a light
  that saved ships on one ledge could be missed.
* About 63% of strandings are ships driven ashore by gales, which no light
  can prevent. Navigational groundings alone show no change either, but
  they are fewer and the intervals wider.
* First-lit years are station years where Rowlett gives them and tower
  years otherwise. Only nine lightship stations could be dated and placed.
  Isle of Man lights are missing.
* Hand labels for the loss-type check and the rock-name exclusions were
  written by Claude, reading each entry, and are in `data/labels/`.

## Run it yourself

```
pip install -r requirements.txt
python src/fetch_wp_wrecks.py      # ~5 min
python src/parse_wp_wrecks.py
python src/fetch_link_coords.py    # ~45 min, serial Wikipedia API
python src/locate_wrecks.py
python src/lights_rowlett.py
python src/lights_coords.py
python src/check_locations.py      # K3
python src/check_labels.py score   # K5
python src/analysis.py             # round 1 (~15 min with K4)
python src/exploratory.py
python src/round2.py
python src/round2_exploratory.py
python src/fetch_lifeboats.py      # round 3 control
python src/round3_geo.py           # placebo hazard positions
python src/round3.py               # (~5 min)
python src/round3_exploratory.py
python src/locate_heldout.py       # round 4 held-out wrecks
python src/round4.py
python src/figures.py              # round figures
python src/story.py                # map animation, summary, landmark, social preview
python -m pytest tests
```

Data: Wikipedia text is CC BY-SA 4.0; Rowlett's directory is used for dates
and coordinates only; Ireland's Wreck Inventory is CC BY 4.0; Natural Earth is
public domain. Round 3 also read Canmore (Historic Environment Scotland, Open
Government Licence) and the EMODnet Human Activities wreck layers (UK
Hydrographic Office subset), which are used only for counts quoted in
[ROUNDS.md](../ROUNDS.md).
