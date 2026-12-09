# Did Lighthouses Work? Pre-registration (round 1)

Written 2026-12-07, before any wreck count was compared across lit and unlit
coasts. At this point the wreck lists, the lighthouse table and the panel code
exist; the place-link coordinates are still downloading. Nothing below has
been estimated.

## Question

When a lighthouse was first lit on the coasts of Britain and Ireland between
1765 and 1898, did ships stop running aground near it?

## Data

* **Wrecks.** Every entry of Wikipedia's "List of shipwrecks in ..." pages for
  1750 to 1914 (1,028 pages, 194,839 entries, mostly from Lloyd's List, The
  Times and other contemporary newspapers). The loss sentence is the first
  sentence of each entry, minus references and the voyage sentence.
* **Place.** The first linked place in the loss sentence that has
  coordinates and is not a large area (country, county, sea, or anything with
  a declared size over 30 km). Kept if inside the British Isles box and
  within 10 km of the Natural Earth 1:10m land boundary.
* **How the ship was lost** (regex, fixed in `src/parse_wp_wrecks.py`):
  `strand` = driven ashore, aground, stranded, struck a rock/bank/sand,
  wrecked on/at/near; `at_sea` = foundered, sank, capsized, abandoned,
  collision, fire, explosion, missing. Unspecified losses and non-losses
  (captures, departures) are dropped.
* **Lights.** Russ Rowlett's Lighthouse Directory pages for England, Wales,
  Scotland, Ireland, Northern Ireland, Guernsey and Jersey. First-lit year is
  "Station established YYYY" when given, otherwise the year of the listed
  tower. Coordinates come from the map links in the entry or from Wikidata
  by ARLHS number. Lightships are left out (Rowlett lists museum ships, not
  stations). Lights within 2 km of each other are one site, dated by the
  earliest. 318 sites; 244 first lit 1765 to 1898.

## Design

Stacked event study. Each site first lit in year T (1765 to 1898) is a
stack with years T-15 to T+15 (T itself dropped). Its controls are sites
first lit after T+15, more than 20 km away. A treated site or a control is
dropped from a stack if another site within 10 km was first lit inside that
window. 206 stacks qualify at R = 10 km (median 107 controls each).

Outcome: wrecks per site, year and loss type within R km of the site.

Main model (Poisson, `pyfixest.fepois`):

    n ~ tp + tp_strand | stack^site^mech + stack^year^mech

`tp` = treated site after lighting; `tp_strand` = the same, for strandings
only. `exp(tp_strand)` is the change in strandings relative to at-sea losses
at the same spot, beyond what happened at not-yet-lit sites in the same
years. Standard errors are clustered by site.

The at-sea losses are the placebo inside the design: a light shows a ship
where the coast is, so it should cut strandings, but it should do little for
founderings, collisions or fires. Changes in traffic, in reporting or in
Wikipedia's coverage should move both kinds of loss together.

## Hypotheses

* **H1 (lights cut strandings).** `exp(tp_strand)` < 1 with the 95% CI
  entirely below 1, at R = 10 km. A drop of at least 15% (point estimate
  <= 0.85) counts as a meaningful effect; a CI below 1 but a point estimate
  above 0.85 is reported as "real but small".
* **H2 (darkness dose).** The effect is larger in October to March, when
  nights at these latitudes last 13 to 17 hours, than in April to September.
  Same model with loss counts split by season, `tp_strand` interacted with
  season, FEs interacted with season. Pass if the winter coefficient is more
  negative than the summer one with one-sided p < 0.05 for the difference.
* **H3 (distance).** Separate models for rings 0-5, 5-15 and 15-30 km.
  Pass if the log effects get weaker outward (0-5 most negative, 15-30
  least) and the 15-30 km CI includes zero.
* **H4 (placebo loss type).** `exp(tp)` (the change in at-sea losses at the
  lit site) has a 95% CI that includes 1. If it fails, at-sea losses moved
  too and H1 is read as a change in reporting or traffic, not in strandings.

## Checks that can void the verdicts

* **K0 (known answer: rock lights).** Wrecks whose loss sentence names the
  rock itself should all but vanish once a rock tower is lit: Smalls 1776,
  Longships 1795, South Rock 1797, Bell Rock / Inchcape 1811, Tuskar 1815,
  Haulbowline 1824, Skerryvore 1844, Fastnet 1854, Bishop Rock 1858,
  Hanois 1862, Wolf Rock 1870, Dhu Heartach 1872, Chicken Rock 1875.
  Pooled over rocks, the share of all British and Irish wrecks naming the
  rock in the 15 years after lighting, divided by the share in the 15 years
  before. Pass if the ratio is below 0.5 with the Poisson 95% CI below 1.
  If K0 fails, the data cannot see a light even where it should be
  obvious, and every verdict is void.
* **K1 (pre-trends).** Event-time version of the main model with 5-year
  bins (-15..-11, -10..-6, -5..-1 for leads; reference -5..-1).
  Fail if the joint Wald test on the two non-reference lead bins has
  p < 0.05 or either lead bin's |log| > 0.2. A failure voids H1 (lights
  might have been built after a run of wrecks and the drop be regression
  to the mean).
* **K2 (placebo dates).** Move every T 20 years earlier and keep only
  windows with no real lighting inside them. Fail if `exp(tp_strand)` has a
  95% CI that excludes 1. A failure voids H1.
* **K3 (locations).** Match Wikipedia wrecks to Ireland's Wreck Inventory
  records that have coordinates, by normalised ship name and exact date.
  Pass if the median distance is 10 km or less. A failure voids H3 and
  moves the main radius to the 75th percentile of that distance (if
  above 10 km), with H1 rerun there and both radii reported.
* **K4 (recovery).** Thin real strandings in treated post-period cells by
  30% (binomial, 50 draws) and re-estimate. Pass if the median ratio of
  thinned to unthinned `exp(tp_strand)` lies in 0.62 to 0.78.
* **K5 (loss-type labels).** 200 random located wrecks labelled by reading
  the full entry (labels written by Claude, disclosed in the README).
  Pass if the regex agrees on strand / at_sea / dropped for at least 85%.
  A failure voids H1, H2 and H4.

## Exploratory (no verdicts)

* Effect by era of first lighting (before 1830, 1830-1860, after 1860:
  coal and candles, Argand reflectors, Fresnel lenses).
* Rock towers vs headland lights.
* Sail vs steam (ship type in the entry).
* A replication on Ireland's Wreck Inventory alone, using its coordinates.

## Known weaknesses, stated in advance

* Wikipedia's lists are only as complete as the newspapers and editors
  behind them. Coverage grows over time and differs between years; the
  stack-by-year FEs absorb that unless it differs between lit and unlit
  coasts in the same years.
* Place links point at the nearest named town or headland, not the wreck.
* First-lit years from Rowlett are station years when stated and tower years
  otherwise, so some sites are dated too late. That smears the effect into
  the leads (K1 would show it).
* Lightships (Nore 1732, Goodwin, Kish and others) are not in the light
  table, so some "unlit" control coasts were in fact lit by a ship.
