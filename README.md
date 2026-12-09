# Did Lighthouses Work?

Between 1765 and 1898 more than two hundred lighthouses were lit for the first
time around Britain and Ireland. Did ships stop running aground near them?

This project lines up 194,839 shipwreck entries from Wikipedia's "List of
shipwrecks in ..." pages (1750-1914, mostly sourced from Lloyd's List and The
Times) with the first-lit dates of 318 light stations, and asks what changed
on the coast around each light once it was lit. The design and the tests were
written down before any result was estimated ([PREREGISTRATION.md](PREREGISTRATION.md)).

![The lighting of the coast](figures/hero_lit_coast.png)

## Short answer

* **On the rock itself, yes.** Thirteen rock towers (Bell Rock, Tuskar,
  Bishop Rock, Wolf Rock and others): in the 15 years before lighting the
  lists name the rock for 19 strandings and 8 losses at sea nearby; in the 15
  years after, 11 strandings and 26 losses at sea. Strandings relative to
  losses at sea fell to 0.18 times (95% CI 0.06 to 0.60). This test was
  added after the results came in (see below), so it is exploratory.
* **Along the coast, no detectable change.** Within 10 km of a newly lit
  light, strandings relative to losses at sea changed by +1% (95% CI -14%
  to +17%), with flat pre-trends and a clean placebo. A drop of more than
  about 14% in that ratio is unlikely given these data. Strandings alone fell
  9% (CI -20% to +4%), and losses at sea fell about as much.
* **Why the two differ:** about 63% of strandings in the lists are ships
  "driven ashore" by gales onto a lee shore, which no light can prevent. But
  navigational groundings (struck, ran aground) show no change either
  (0.96, CI 0.77 to 1.19), so this is not the whole story. Wreck locations
  are the nearest named town or headland, which blurs anything finer than a
  few kilometres.

By the registered rules **every verdict is void**: the known-answer check
(K0) failed. Details below.

**Round 2 (pre-registered separately) mostly takes the rock result back.**
On 40 hazards that round 1 did not use (27 rock and island towers, 13
lightship banks), strandings naming the hazard did not fall after lighting:
0.94 times the national trend (95% CI 0.77 to 1.15). What did change is how
often ships lost at sea were reported "off" the hazard: 2.0 times (1.2 to
3.4). So the on-rock vs off-rock split replicates (0.30), but mainly because
the light made the hazard a landmark, not because fewer ships hit it. Adding
lightship stations to the coast panel changes nothing (1.00). See
[Round 2](#round-2).

**Round 3 checks the answer five ways, and it holds.** Ireland's own wreck
inventory, a source compiled independently of Wikipedia, shows no clearing
of lit hazards either (0.85, CI 0.46 to 1.57, underpowered). A better
estimator leaves round 2's British result at 1.03 (0.53 to 2.00). Lifeboat
stations neither raise reported strandings nor change the lighting estimate.
The night test failed in a surprising direction: near newly lit lights,
navigational groundings fell in short-night (summer) months (0.53, CI 0.33
to 0.84) and not in long-night months (1.18). Looked at after the fact, that
fits the tower working as a daytime landmark rather than a light. See
[Round 3](#round-3).

**Round 4 tested that summer drop on 8,011 wrecks no earlier round used, and
it did not return.** Near newly lit lights, held-out navigational groundings
in short-night months were 1.12 times their earlier level (CI 0.34 to 3.69),
and nothing in the darkness gradient points to a daylight effect. Round 3's
summer drop looks like chance. See [Round 4](#round-4).

**Overall:** across four pre-registered rounds, no test found that first
lighting reduced strandings near a light or on the hazard it marked. The one
robust change is in how losses were reported: after lighting, ships lost at
sea were placed "off" the new light.

## Data

| What | Source | Notes |
|---|---|---|
| Wrecks | Wikipedia "List of shipwrecks in ..." pages, 1750-1914 (1,028 pages) | 194,839 entries; 42,874 placed on the coasts of Britain, Ireland, Man and the Channel Islands |
| Wreck place | first linked place in the loss sentence with Wikipedia coordinates | ships, counties, rivers, estuaries and big islands skipped; within 10 km of the coast |
| Loss type | regex on the loss sentence | strand: ashore, aground, struck, wrecked on; at sea: foundered, sank, capsized, collision, fire |
| Lights | Russ Rowlett's Lighthouse Directory | first-lit = "station established" year, else tower year; coordinates from map links or Wikidata by ARLHS number; lights within 2 km merged |
| Location check | Ireland's Wreck Inventory (National Monuments Service, CC BY 4.0) | records with coordinates |
| Coast | Natural Earth 1:10m land and countries | |

## Design

Stacked event study. Each site first lit in year T is compared, over T-15 to
T+15, with sites first lit after T+15 that are more than 20 km away. The
outcome is wrecks per site, year and loss type within the radius. Poisson
with stack-site-type and stack-year-type fixed effects, standard errors
clustered by site. The main coefficient compares strandings to losses at sea
at the same spot: a light shows where the coast is, so it should cut
strandings but not foundering, collisions or fires, while changes in traffic
or in how many wrecks were recorded should move both.

## Registered results

| | Test | Result (95% CI) | Verdict |
|---|---|---|---|
| H1 | Strandings fall vs at-sea losses within 10 km (CI below 1, drop of 15%+) | +1% (-14% to +17%) | fail |
| H2 | Bigger effect in Oct-Mar than Apr-Sep | winter +3% (-14% to +23%), summer -7% (-25% to +16%), one-sided p 0.77 | fail |
| H3 | Effect weakens with distance; none at 15-30 km | 0-5 km -5% (-22% to +17%); 5-15 km +3% (-13% to +22%); 15-30 km +12% (-2% to +29%) | pass (on point estimates of three nulls) |
| H4 | At-sea losses unchanged at the lit site | -10% (-24% to +7%) | pass |
| K0 | Wrecks naming a rock tower's rock fall below half after lighting | ratio 1.16 (0.73 to 1.85) | fail: voids all verdicts |
| K1 | No pre-trend (leads joint p >= 0.05, each lead within 0.2 log) | p 0.93, largest lead 0.04 | pass |
| K2 | Placebo dates 20 years early show nothing | +4% (-13% to +24%), 256 stacks | pass |
| K3 | Median distance to Irish inventory coordinates <= 10 km | 1.8 km (n 12; 90th pct 49 km) | pass (small n) |
| K4 | Planted 30% drop recovered (ratio 0.62-0.78) | median 0.70 (10-90%: 0.69-0.71) | pass |
| K5 | Regex loss type agrees with reading >= 85% | 91.5% of 200 | pass |

Panel: 206 stacks, 292 sites, 39,677 classified wrecks (29,979 strandings, 9,698 at sea). Strandings alone, without the at-sea comparison: -9% (-20% to +4%).

![Event study](figures/event_study.png)

![Distance and season](figures/rings_seasons.png)

## The failed known answer, and what it showed

K0 asked whether wrecks naming a rock tower's rock dropped by more than half
after the tower was lit. They did not: the ratio was 1.16. Reading the
entries shows why. Before lighting, a rock is named almost only when a ship
hits it ("struck the Tuskar Rock"). After lighting, the tower becomes the
landmark that reports are written against ("foundered off the Tuskar Rock",
"run down off the Wolf Rock Lighthouse"). Counting every mention mixes the
two. Splitting them gives the post-hoc result above. Because the split was
chosen after seeing the failure, it is reported as exploratory, not as a
rescue of K0.

![Rock towers](figures/rock_lights.png)

## Exploratory results

| | What | Result (95% CI) |
|---|---|---|
| E1 | Rock towers: strandings on the rock vs losses at sea off it, after vs before | 0.18 (0.06 to 0.60) |
| E2 | Navigational groundings (7,941: struck, ran aground) vs at sea, 10 km | -4% (-23% to +19%); 0-5 km -4% (-30% to +31%) |
| E2 | Driven ashore (18,806) vs at sea, 10 km | +2% (-15% to +21%); 0-5 km -4% (-23% to +20%) |
| E3 | Lights first lit 1765-1829 (66 stacks) | -16% (-41% to +19%) |
| E3 | Lights first lit 1830-1859 (71 stacks) | +14% (-6% to +38%) |
| E3 | Lights first lit 1860-1898 (69 stacks) | -12% (-32% to +12%) |

## Round 2

Pre-registered in [PREREGISTRATION_ROUND2.md](PREREGISTRATION_ROUND2.md)
(sha256 prefix 52cc600a432c782b, logged before any count was split by
period). The hazard list, name patterns and exclusions are in
`src/round2_hazards.py`; the exclusions came from reading random hits with
the years hidden (ships called *Pladda*, Bull Rock in Nova Scotia, the
Anglesey Mouse banks and so on).

The main measure is new: strandings whose loss sentence names the hazard, in
the 15 years after first lighting vs the 15 years before, divided by what the
national trend in located British and Irish strandings predicts. It does not
involve at-sea losses, so the landmark effect from round 1 cannot produce it.

![Round 2](figures/round2_hazards.png)

| Test | What | Result | Verdict |
|---|---|---|---|
| P1 | Strandings naming 40 new hazards (148 before, 278 after vs 295 expected) | 0.94 (0.77 to 1.15) | fail |
| P2 | Strandings vs at-sea losses at the hazard | 0.30 (0.14 to 0.67) | pass |
| P3 | At-sea losses naming the hazard (19 before, 56 after vs 28 expected) | 2.02 (1.20 to 3.39) | pass |
| P4 | Coast panel with 8 lightship stations added (210 stacks) | 1.00 (0.86 to 1.17) | fail |
| C1 | Placebo: 5 never-lit hazards, 42 pseudo-dates | 0.94 (0.80 to 1.11) | pass |
| C2 | At least 40 pre-period strandings | 148 | pass |
| C3 | P1 without Goodwin Sands | 1.34 (1.05 to 1.71) | fail |
| C4 | Towers / lightship banks | 1.10 (0.71 to 1.70) / 0.91 (0.73 to 1.14) | no verdict |

Reading it:

* **The lights did not clear their own hazards** on this sample. The
  placebo hazards (Manacles, Doom Bar, Black Middens, Brisons, Runnelstone)
  show the same 0.94, so even the small dip is what unlit hazards did.
* **The landmark effect is confirmed** on new hazards: after lighting, at-sea
  losses are twice as often placed "off" the light. That is what drives P2
  below 1, which the pre-registration warned about.
* **One hazard carries the pooled estimate.** The Goodwin Sands (52
  strandings before, 79 after, 146 expected) is a third of the sample.
  Without it strandings rise (1.34), led by Thames banks such as the Long
  Sand, Tongue and Girdler, where a lightship also seems to have given a
  bank a name that reporters then used.
* **Round 1's rocks look weaker on the same footing** (post hoc). With this
  round's strandings-only measure the 13 round-1 rocks give 0.49 (0.23 to
  1.02), against 0.18 on the on/off split. Some of round 1's effect was the
  landmark denominator; what is left is small samples on a few famous rocks.

Post hoc variants (`results/round2_exploratory.json`): dropping hazards
with no stranding before lighting (they add to "after" but not to
"expected") gives 0.89 (0.73 to 1.09); also dropping sentences that name the
light itself gives 0.88 (0.72 to 1.08). The P1 intervals are plain Poisson
and ignore overdispersion, so they are, if anything, too narrow.

## Round 3

Pre-registered in [PREREGISTRATION_ROUND3.md](PREREGISTRATION_ROUND3.md)
(sha256 prefix a663560f210abdd3 after one descriptive count was corrected
before any analysis; both hashes are in LOG.md). Inputs are in
`src/round3_hazards.py`.

**What the data allowed.** No open source gives real positions with loss
dates for this period. Canmore (Scotland) publishes positions without
dates, and its record pages refuse scripts. England's marine record has no
bulk download. The UK Hydrographic Office layer has 1,218 dated wrecks
1750-1913, only 99 of them before 1850. Within 2 km of a newly lit light it
holds 8 wrecks in the 15 years before and 10 after, too few to use.
Time of day is almost never recorded (189 of 194,839 Wikipedia entries,
8 of 13,035 Irish records), so the night test uses hours of darkness for
each loss's month and latitude.

**Estimator.** Every hazard test now uses a Poisson model with hazard fixed
effects, the national count as an offset and standard errors clustered by
hazard. It also reports leave-one-out results for every hazard and a sign
test (how many hazards had fewer losses after lighting than the trend
predicts).

![Round 3](figures/round3.png)

| Test | What | Result | Verdict |
|---|---|---|---|
| R1 | Ireland: records placed on 21 lit hazards (27 before, 30 after; 13 hazards with records) | 0.85 (0.46 to 1.57) | fail, underpowered (K3) |
| R2 | Ireland: records placed off them | 1.34 (0.42 to 4.25) | fail |
| R3 | Coast, navigational groundings vs at sea: long nights / short nights | 1.18 / 0.53; ratio 2.25 (1.35 to 3.74) | fail (wrong direction) |
| R4 | Strandings within 10 km after a lifeboat station opens (199 stacks) | 1.02 (0.89 to 1.16) | no reporting rise |
| R5 | Round 1 coast model with a lifeboat control | 1.005, unchanged from 1.005 | pass |
| R6 | Round 2's 40 British hazards, new estimator | 1.03 (0.53 to 2.00) | re-analysis |
| R6 | towers / lightship banks (lightship sentences removed) | 1.15 (0.61 to 2.16) / 1.00 (0.44 to 2.29) | re-analysis |
| R6 | at-sea losses off the same hazards | 1.94 (0.81 to 4.68); 15 of 19 hazards rose | re-analysis |
| K1 | Ireland: 15 never-lit placebo hazards, 157 pseudo-events | 1.07 (0.73 to 1.55) | pass |
| K2 | Britain: 13 never-lit placebo hazards, 131 pseudo-events | 1.14 (0.90 to 1.44) | pass |
| K3 | At least 40 Irish "on" records before lighting | 27 | fail (underpowered) |
| K4 | Irish leave-one-out | no omission moves the CI across 1 | pass |

Reading it:

* **No clearing, in either source.** The Irish inventory points the same way
  as Wikipedia but is too thin to say more (27 records before lighting).
  With clustered errors, round 2's British estimate widens to 0.53-2.00
  around 1.03; the placebo hazards drift by about as much (1.07, 1.14).
* **The landmark effect is weaker once errors are clustered** (1.94, CI
  0.81 to 4.68) but shows up hazard by hazard: at 15 of 19 hazards, at-sea
  losses rose after lighting by more than the trend (sign test p = 0.02).
* **Lifeboats are not the confound.** Reported strandings did not rise when
  a lifeboat station opened, and controlling for lifeboats leaves the coast
  estimate where it was.
* **The night test came out backwards.** If lights worked at night,
  groundings should have fallen most when nights are long. They fell only
  in short-night months. Post hoc (`results/round3_exploratory.json`):
  * Navigational groundings near new lights fell to 0.59 (0.40 to 0.87) in
    short-night months, with at-sea losses flat.
  * Driven-ashore strandings show nothing in either season (1.00 short,
    0.90 long).
  * With a single 12-hour cut the drop shrinks to 0.71 (0.54 to 0.93).

  A tower is also a daymark, and summer brings more daylight sailing and
  fewer gales. This could be the one place the buildings helped, or chance
  among the many tests these three rounds have run. It would need its own
  pre-registered round.

## Round 4

Pre-registered in [PREREGISTRATION_ROUND4.md](PREREGISTRATION_ROUND4.md)
(sha256 prefix 844d1c5b779efc53).

**Held-out wrecks.** Rounds 1-3 only used Wikipedia entries whose place was
a link with coordinates. `src/locate_heldout.py` places the rest where the
loss sentence names a known coastal place in plain text. It drops:
* names that run on into a large area ("Bristol Channel");
* generic names (Black Rock, Ness);
* names often used abroad.

That gives 8,011 new entries; 47 of 50 placements were right in a year-blind
audit, and the three errors were a kind of name now excluded. The design is
round 1's coast panel (10 km), fitted to navigational groundings by darkness
bin, with controls rather than at-sea losses as the comparison.

![Round 4](figures/round4.png)

| Test | What | Result | Verdict |
|---|---|---|---|
| D1 | Effect in long-night vs short-night months (daylight gradient) | 0.68 (0.18 to 2.54) | fail |
| D2 | Short-night months (under 10 h of darkness) | 1.12 (0.34 to 3.69) | fail |
| D3 | Long-night months (14 h or more) | 0.76 (0.46 to 1.24) | fail |
| G1 | Driven ashore, short nights | 0.50 (0.18 to 1.41) | pass |
| G2 | At sea, short nights | 0.63 (0.26 to 1.54) | pass |
| G3 | Placebo dates 20 years early | short 0.59 (0.21 to 1.66); gradient 2.24 (0.66 to 7.60) | pass |
| G4 | Navigational groundings in treated windows | 380 | pass |

Secondary, on data already seen:
* **S1, pooled.** Pooled with round 3's located wrecks, short-night months
  give 0.65 (0.45 to 0.94), but almost all of that weight comes from round 3.
* **S2, conspicuousness.** If the drop came from seeing the tower, high
  lights should show it more. They show it less: 0.92 for lights 30 m or
  higher vs 0.57 for lower ones.

Reading it: the held-out wrecks show no summer drop. The checks are clean,
and the test had 380 groundings in treated windows, but its intervals are
wide. It cannot rule out an effect of round 3's size; it can only say the
pattern did not reappear. Taken with S2 running the wrong way, the
daymark reading is not supported. The honest summary of round 3's result is
a chance finding among many tests.

## Limitations

* The lists are only as complete as the newspapers and editors behind them.
  Coverage grows over time and is thin before 1800 and after 1880.
* A wreck's place is the nearest named town or headland, often where it was
  reported from. Twelve Irish wrecks could be matched to the Irish inventory,
  with a median gap of 1.8 km but a 90th percentile of 49 km.
* First-lit years are station years where Rowlett gives them and tower years
  otherwise. Round 1 left lightships out; round 2 adds nine stations whose
  first year and position could be sourced (most of the 74 known stations
  have neither in Wikidata). Isle of Man lights are missing.
* Hand labels for the loss-type check (K5) and the rock-name exclusions were
  written by Claude, reading each entry, and are in `data/labels/`.

## Reproduce

```
python src/fetch_wp_wrecks.py      # ~5 min
python src/parse_wp_wrecks.py
python src/fetch_link_coords.py    # ~45 min, serial Wikipedia API
python src/locate_wrecks.py
python src/lights_rowlett.py
python src/lights_coords.py
python src/check_locations.py      # K3
python src/check_labels.py score   # K5
python src/analysis.py             # K0-K4, H1-H4 (~15 min with K4)
python src/exploratory.py
python src/round2.py               # P1-P4, C1-C4
python src/round2_exploratory.py
python src/fetch_lifeboats.py      # round 3 control
python src/round3_geo.py           # placebo hazard positions
python src/round3.py               # R1-R6, K1-K4 (~5 min)
python src/round3_exploratory.py
python src/locate_heldout.py       # round 4 held-out wrecks
python src/round4.py               # D1-D3, G1-G4, S1-S2
python src/figures.py
python -m pytest tests
```

Data: Wikipedia text is CC BY-SA 4.0; Rowlett's directory is used for dates
and coordinates only; Ireland's Wreck Inventory is CC BY 4.0; Natural Earth is
public domain. Round 3 also read Canmore (Historic Environment Scotland, Open
Government Licence) and the EMODnet Human Activities wreck layers (UK
Hydrographic Office subset), which are used only for the counts quoted above.
