# Did Lighthouses Work? Pre-registration (round 4)

Written 2026-12-08, before any round-4 count was split by period. Round 3's
night test came out backwards: near newly lit lights, navigational groundings
fell in short-night months (0.53 relative to at-sea losses; 0.59 in absolute
terms, CI 0.40 to 0.87) and not in long-night months (1.18). Driven-ashore
strandings showed nothing. A tower is also a daymark, so one reading is that
the buildings helped by day, not by night. That reading was formed after the
results. Round 4 tests it on wrecks that no earlier round used.

## Held-out data

`src/locate_heldout.py` places Wikipedia entries that rounds 1-3 never
located: entries whose place was plain text, not a link with coordinates.
Rules, fixed before any count by period:

* Only entries not in the round-1 located set, matched on page, ship and
  date.
* The place is a name from the round-1 gazetteer that follows at, on, near,
  off, in, upon or onto.
* A name is dropped if:
  * it runs on into a large-area word ("Bristol Channel", "Cardigan Bay");
  * it is a generic feature name (Black Rock, Ness, Knock...);
  * more than 20% of its mentions anywhere in the lists carry a foreign
    marker (61 names dropped).
* Sentences with a foreign marker are dropped.

Result: 8,011 entries, 7,556 of them with a month. Of those, 1,564 are
navigational groundings, 4,358 driven ashore and 1,244 at-sea losses.

Two year-blind audits of random placements:
* 47 of 50 were correct.
* All three errors were one-word generic names (Rock, Ness, Knock), now
  excluded.

Navigational vs driven ashore uses round 1's E2 patterns. Hours of darkness
come from the month and latitude of each loss (round 3 formula). Bins:
* **short:** under 10 hours;
* **mid:** 10 to 14 hours;
* **long:** 14 or more hours.

## Design

Round 1's stacked design, with:
* sites: the 318 light stations;
* radius: 10 km;
* treated window: first lighting ±15 years, with no other light lit within
  10 km;
* controls: not-yet-lit sites.

Counts are taken per site, year and darkness bin. The Poisson model has
fixed effects `stack^site^bin + stack^year^bin` and treated-by-post terms
for each bin, `tp_short`, `tp_mid` and `tp_long`. Standard errors are
clustered by site. Each loss type is fitted separately.

Power: the treated windows hold 61 navigational groundings in short-night
months. That is why the primary test uses all three bins.

## Hypotheses

* **D1 (daylight gradient, primary).** For navigational groundings,
  `exp(tp_long - tp_short)`. Pass if it is above 1 with CI above 1: the
  lights' effect is weaker when nights are long.
* **D2 (summer drop replicates).** Navigational groundings, `exp(tp_short)`.
  Pass if it is 0.75 or less with CI below 1.
* **D3 (night benefit, round 3's original prediction).** Navigational
  groundings, `exp(tp_long)`. Pass if CI below 1. Expected to fail if the
  daylight reading is right.

## Checks

* **G1 (gales).** Driven-ashore strandings, `exp(tp_short)`. If the CI is
  below 1, a summer drop is not specific to navigation, and D2 is void.
* **G2 (at sea).** At-sea losses, `exp(tp_short)`. Same rule: CI below 1
  voids D2.
* **G3 (placebo dates).** D1 and D2 with every lighting date moved 20 years
  earlier (round 1's K2 rules). If either CI excludes 1 in the registered
  direction, D1 or D2 is void.
* **G4 (power).** At least 150 navigational groundings in treated windows
  across all bins; otherwise D1 is reported as underpowered.

## Secondary (no verdicts)

* **S1 (pooled).** D1 and D2 on round 3's located set plus the held-out set.
  The located set was already seen, so S1 only shows the combined size.
* **S2 (conspicuousness, seen data).** On the located set: short-night
  `exp(tp_short)` for lights with a focal height of 30 m or more vs under
  30 m. If the drop comes from seeing the tower, high lights should show it
  more.

## Known weaknesses

* The held-out entries come from the same lists as rounds 1-3. They are new
  observations, not a new source.
* Text placement is coarser than linked places: the town or feature named,
  not the wreck site.
* Hours of darkness stand in for the time of loss, and summer also differs
  in traffic and weather; G1 and G2 are there for that.
