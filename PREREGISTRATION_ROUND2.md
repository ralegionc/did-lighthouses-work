# Did Lighthouses Work? Pre-registration (round 2)

Written 2026-12-08, after round 1 and before any round-2 count was split by
period. Round 1 found that the 13 rock towers it tested cleared their own
rock (exploratory, 0.18) while the coast around new lights showed no change,
and that after lighting the tower becomes a landmark that at-sea losses are
reported against. Round 2 tests the first finding on hazards that round 1 did
not use, tests the landmark explanation directly, and adds lightship stations
to the coast panel.

## Hazards

`src/round2_hazards.py` holds every input, fixed before any outcome:

* **40 lit hazards**: 27 rock or island towers first lit 1790 to 1895, from
  the round-1 Rowlett table, and 13 sandbanks or reefs marked by a lightship
  (Owers 1788, Newarp 1790, Goodwin 1795, Long Sand/Sunk 1802, Kish 1811,
  Coningbeg 1824, Mouse 1838, Kentish Knock 1840, Seven Stones 1841, Tongue
  1847, Girdler 1848, Varne 1860, Royal Sovereign 1875). Lightship years
  come from Wikipedia text: Goodwin Sands ("In 1795, the first lightship
  was positioned"), Seven Stones Reef ("since 1841"), Kish Bank (1811),
  Varne Bank ("since October 1860"), Thames Estuary (Sunk 1802, Swin Middle
  1837, Mouse 1838, Kentish Knock 1840, Tongue 1847, Girdler 1848), Royal
  Sovereign Lighthouse ("since 1875"), the GB lightvessel stations page
  (Owers 1788), Lightvessels in Ireland (Coningbeg 1824), Wikidata
  (Newarp 1790). None of the 13 round-1 rocks are included.
* **5 placebo hazards** never lit before 1914: the Manacles, Doom Bar, Black
  Middens, Brisons, Runnelstone. Pseudo-dates every 10 years 1780-1890; a
  pseudo-event is dropped if a real light within 10 km was first lit in its
  window.
* Name patterns and exclusions were fixed by reading up to 10 random hits
  per hazard **with years hidden**. That removed ships named Pladda and
  Sanda, the Anglesey Mouse banks, Tory Channel (New Zealand), Bull Rock
  (Nova Scotia), the Cow and Calf (Cork) and Leman and Ower (Norfolk), and
  dropped the Shingles placebo (it lies beside the Needles light).

Mentions are counted in all 194,839 parsed entries, 1750-1913, over the 15
years before and after each first lighting (the lighting year dropped).
"Stranding" and "at sea" are the round-1 regex classes.

## Hypotheses

* **P1 (lights clear their own hazard).** Strandings naming the hazard,
  after vs before, relative to all located British and Irish strandings in
  the same years. Pooled: observed after / expected after, where expected =
  before x (all strandings after / all strandings before). Pass if the ratio
  is 0.67 or less and its 95% CI (Poisson, log scale) is below 1.
  This is the primary test. It does not use at-sea losses, so the landmark
  effect cannot produce it.
* **P2 (round-1 split replicates).** Strandings on vs at-sea losses off the
  hazard, after vs before (Poisson with hazard-by-type and hazard-by-period
  FEs, as in round 1 E1). Pass if the rate ratio is below 0.5 with CI below 1.
  Read with care: the landmark effect alone pushes this ratio down.
* **P3 (landmark effect).** At-sea losses naming the hazard, after vs
  before, relative to all located British and Irish at-sea losses. Pass if
  the ratio is 1.5 or more with CI above 1.
* **P4 (lightships on the coast).** The round-1 main model (R = 10 km,
  `exp(tp_strand)`) rerun with 9 lightship stations added as sites (Nore,
  Dudgeon, Goodwin, Sunk, Kentish Knock, Seven Stones, Tongue, Varne, Royal
  Sovereign; positions from Wikipedia/Wikidata). Pass if the estimate is
  below 1 with CI below 1. We expect a null, as in round 1; the test is
  registered in the direction the lights should work.

## Checks

* **C1 (placebo hazards).** P1's statistic on the placebo pseudo-events.
  Fail if its 95% CI excludes 1. A failure voids P1 (strandings on named
  hazards drift over time for reasons other than lighting).
* **C2 (power).** At least 40 pre-period strandings pooled over lit hazards.
  Otherwise P1 is reported as underpowered, whatever its CI.
* **C3 (one hazard).** P1 rerun without the hazard with the most pre-period
  strandings. Fail if the CI no longer excludes 1. A failure marks P1 as
  "carried by one hazard".
* **C4 (towers vs lightships).** P1 separately for towers and lightships.
  No verdict; reported because a lightship sits off the bank rather than on
  it.

## Known weaknesses

* Name counts depend on how editors and newspapers named places; the
  placebo hazards check drift in that.
* Rowlett years are tower years where no station year is given, so some
  towers may be dated late.
* Lightship positions are station positions in recent records, which may
  have moved.
