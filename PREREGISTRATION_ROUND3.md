# Did Lighthouses Work? Pre-registration (round 3)

Written 2026-12-08, after rounds 1 and 2 and before any round-3 count was
split by period. Round 2 found that strandings naming a hazard did not fall
after it was lit, while losses at sea were twice as often reported "off" it
(the landmark effect). Round 3 does five things:

1. tests the same question on an **independent source** (Ireland's Wreck
   Inventory, not Wikipedia);
2. tests a **night** prediction (lights work only in the dark);
3. measures a **reporting** confound (lifeboat stations);
4. **fixes the statistics** of round 2 and widens its placebo;
5. reads **lightships** apart from towers.

## What was checked before writing this

* **Real positions.** Canmore's bulk file (Scotland, 25,000 maritime records)
  has positions but no loss dates, and its record pages refuse scripts.
  England's National Marine Heritage Record has no bulk download. The UK
  Hydrographic Office wreck layer (via EMODnet) has 1,218 dated, positioned
  wrecks lost 1750-1913 around Britain and Ireland, but only 99 before
  1850 and almost all sank offshore. Ireland's Wreck Inventory has 13,035
  records 1750-1913, of which 502 have coordinates. **A test on real
  positions is not possible with open data**; the UKHO layer is reported
  descriptively only.
* **Time of day.** Wikipedia loss text mentions night in 189 of 194,839
  entries; the Irish inventory in 8 of 13,035. No bulk source records time of
  day. The night test therefore uses **hours of darkness** for the month and
  latitude of each loss. This is close to round 1's winter/summer test (H2,
  which failed), refined by latitude and restricted to navigational
  groundings to remove gales.
* **Lifeboat stations.** 404 station articles on Wikipedia; 301 have an
  opening year up to 1898 and coordinates (`src/fetch_lifeboats.py`).
* **Traffic and the telegraph.** No usable series by place and year was
  found. The stacked design's year effects absorb common trends; nothing
  more is claimed.

## Inputs (fixed in `src/round3_hazards.py`)

* **Irish lit hazards (21)**: South Rock 1797, Kish 1811, Tuskar 1815,
  Coningbeg/Saltees 1824, Haulbowline (Carlingford) 1824, Skelligs 1826,
  Maidens 1829, Tory Island 1832, Eagle Island 1835, Slyne Head 1836,
  Roancarrigmore 1847, Fastnet 1854, Beeves Rock 1855, Rathlin O'Birne
  1856, Rockabill 1860, Bull Rock 1864, Calf Rock 1866, Inishtearaght
  (Blaskets) 1870, Ballagh Rocks 1875, Straw Island 1878, Muglins (Dalkey
  Island) 1880. Arklow Bank and Blackwater Bank had lightships but no
  sourced date, so they are in neither group.
* **Irish placebo hazards (15)** never lit before 1914: Clogher Head, Bray
  Head, Lambay, Carnsore Point, Malin Head, Achill Head, Kerry Head, Helvick
  Head, Power Head, Cahore Point, Crow Head, Toe Head, Ballyshannon Bar,
  Wexford Bar, Splaugh Rock.
* **British placebo hazards (13)** for the Wikipedia data: the 5 of round 2
  plus Kimmeridge Ledges, Chesil Beach, Mixon/Selsey Bill, Herd Sand,
  Gilstone, Crim Rocks, Rattray Head, the Stags (Lizard). Hoyle Bank, Burbo
  Bank, Haisborough and Scroby Sands and Carr Rocks were dropped before any
  count because lightships of unknown date lay near them.
* Placebo pseudo-dates: every 10 years 1780-1890; a pseudo-event is dropped
  if any light or lightship within 10 km was first lit in its 31-year window.
* Name patterns and exclusions were set by reading random hits with years
  hidden.
* **On vs off (Irish).** A record is "off" the hazard when its Place of Loss
  carries a qualifier such as "off", "near", "between", "N of", a distance
  in miles or leagues, or "inside"/"outside" (regex `OFF` in the hazard
  file); otherwise "on". A year-blind read of 40 hazard records found no
  misclassification.

## Estimator (used for every hazard test below)

For each hazard (or pseudo-event) and period (15 years before, 15 after,
lighting year dropped), count the records; offset is the log of all records
of the same source and class in those years (national trend). Fit a Poisson
GLM with hazard fixed effects and a `post` term; report `exp(post)` with
**cluster-robust standard errors by hazard**. Hazards with no records in
either period drop out. This replaces round 2's ratio of sums, which let
hazards with no strandings before lighting add to "after" without adding to
"expected" and ignored overdispersion.

Reported alongside: leave-one-out over every hazard (smallest and largest
estimate) and the share of hazards with fewer records after lighting than the
national trend predicts (sign test).

## Hypotheses

* **R1 (Irish, on the hazard).** Records placed on a lit Irish hazard, after
  vs before. Pass (lights cleared the hazard) if `exp(post)` <= 0.67 and the
  95% CI is below 1.
* **R2 (Irish, landmark).** Records placed off a lit Irish hazard. Pass if
  `exp(post)` >= 1.5 and the CI is above 1.
* **R3 (night).** Coast panel as round 1 (R = 10 km), with strandings
  restricted to navigational groundings (struck, ran aground and similar,
  not "driven ashore"), split by darkness: long nights (14 or more hours of
  darkness at the wreck's latitude in its month) and short nights (under 10
  hours). Pass if the lighting effect on groundings relative to at-sea
  losses is lower in long-night months than in short-night months: ratio of
  the two below 1 with CI below 1.
* **R4 (lifeboats and reporting).** Lifeboat station openings 1800-1898 as
  events in the stacked design (10 km). Reported strandings within 10 km,
  after vs before relative to controls (`exp(tp + tp_strand)`). This is a
  check on measurement, not on lights: a ratio above 1 with CI above 1
  means rescue presence raises reported strandings.
* **R5 (lights net of lifeboats).** Round 1's main coast model rerun with a
  time-varying indicator "lifeboat station open within 10 km", interacted
  with loss type. Reported as the change in the lighting estimate; pass if
  the estimate stays within 5 percentage points of round 1's (+1%).
* **R6 (British hazards, fixed estimator).** Round 2's 40 hazards with the
  estimator above: all, towers, lightship banks (lightship banks with
  sentences naming the lightship removed). These data were seen in round 2,
  so R6 has no pass/fail; it shows whether round 2's reading survives the
  better estimator.

## Checks

* **K1 (Irish placebo).** R1's estimator on Irish placebo pseudo-events,
  "on" records. Fail if the CI excludes 1; a failure voids R1.
* **K2 (British placebo).** R6's estimator on the 13 British placebo hazards.
  Reported; a CI excluding 1 means named-hazard counts drift on their own.
* **K3 (power).** At least 40 "on" records before lighting, pooled over Irish
  hazards; otherwise R1 is reported as underpowered.
* **K4 (one hazard).** R1 leave-one-out; if any single omission moves the CI
  across 1, R1 is marked "carried by one hazard".

## Known weaknesses

* The Irish inventory and Wikipedia share sources (Lloyd's List), so they are
  independent compilations, not independent observations.
* Hours of darkness are a stand-in for the time of loss.
* Lifeboat opening years come from article text (the first year mentioned
  near "established/opened"), not a register.
