# Log

## 2026-12-07

* Chose project from the open-brief pitch (Did Lighthouses Work?).
* Ireland's Wreck Inventory (data.gov.ie, 17,981 records): dates good, but only 9 descriptions say "night", so the night-vs-day placebo from the pitch is impossible. Replaced by loss type (stranding vs at-sea) and season (night length).
* Switched main wreck source to Wikipedia's "List of shipwrecks in ..." pages 1750-1914: 1,028 pages, 194,839 entries, with loss sentence and linked places. Irish inventory kept for the location check (K3).
* Lights from Rowlett's Lighthouse Directory (996 entries, 465 with year and coordinates, 318 sites after 2 km merge). Isle of Man page not found on Rowlett; IoM lights are missing.
* PREREGISTRATION.md written before any outcome was estimated. sha256 prefix: b9b3ae9249aecb4e (23:37 EST).

## 2026-12-08

* Place-coordinate fetch bug: `prop=coordinates` returns at most 10 coordinates per request unless `colimit=max`, so the first pass left ~78% of places blank (Gibraltar, Dungeness, County Kerry...). Fixed and refetched the blanks.
* Locator rules tightened after a dry run, before any outcome was estimated: skip links to ships (their articles carry the ship's own wreck site), big islands/island groups, counties and rivers (River Thames was the second most common "place"); keep only wrecks whose nearest country is GBR, IRL, IMN, GGY or JEY (drops ~1,900 French-coast wrecks in the box). Recorded in the docstring of `src/locate_wrecks.py`.
* Also skipped estuaries and firths (Humber, Thames Estuary, Solent, Firth of ...), matched on link text as well as the redirect target.
* Located 42,874 wrecks on British/Irish coasts; 39,677 classified (29,979 strandings, 9,698 at sea) in 1750-1913.
* K5 passed (91.5%, labels by Claude in data/labels/k5_labels.csv). K3 passed on only 12 matched Irish wrecks (median 1.8 km, 90th pct 49 km).
* Round 1 run: K0 FAILED (ratio 1.16): after lighting, reports name the tower as a landmark for at-sea losses ("foundered off the Tuskar"), so all verdicts are void by the registered rule. H1 +1% (-14 to +17), H2 fail, H3 technical pass on three nulls, H4 pass, K1 p 0.93, K2 pass, K4 0.70.
* Exploratory (written after the results): rocks split on vs off the rock 0.18 (0.06-0.60); 63% of strandings are "driven ashore"; navigational groundings -4% (-23 to +19); no era pattern. Name exclusions for rocks found by reading hits (Tusket Bell Rock, Wolf Rock off Audierne, North Bishop, Hen and Chicken Rocks).
* Figures: hero_lit_coast, event_study, rings_seasons, rock_lights. 14 tests pass.

## 2026-12-08 (round 2)

* Lightship years sourced from Wikipedia text (Goodwin 1795, Seven Stones 1841, Kish 1811, Varne 1860, Thames Estuary stations, Royal Sovereign 1875, Owers 1788, Coningbeg 1824) and Wikidata (Newarp 1790); only 30 of 74 stations have Wikidata coordinates and 4 have dates.
* Hazard name patterns audited year-blind (10 random hits each); exclusions recorded in src/round2_hazards.py.
* PREREGISTRATION_ROUND2.md written before any round-2 split by period. sha256 prefix: 52cc600a432c782b (12:11 EST).
* P2 Poisson fit returned NaN (discrete Newton, many zero cells); refit with GLM IRLS, same model.
* Round 2 results (src/round2.py): P1 0.94 (0.77-1.15) fail; P2 0.30 (0.14-0.67) pass; P3 2.02 (1.20-3.39) pass; P4 1.00 (0.86-1.17) fail, 8 lightships added (Royal Sovereign merged into the 1875 tower site); C1 placebo 0.94 (0.80-1.11) pass, 42 pseudo-events; C2 148 pre strandings pass; C3 without Goodwin 1.34 (1.05-1.71) fail; C4 towers 1.10, lightships 0.91.
* Exploratory after results (src/round2_exploratory.py): pre>=1 hazards 0.89; also without light-word sentences 0.88; round-1 rocks on the P1 measure 0.49 (0.23-1.02). Reading: landmark effect confirmed on new hazards, no clearing of strandings; round-1 rock effect partly a denominator artefact.
* Weakness found after running: hazards with zero pre-period strandings add to observed but not expected in P1 (14 strandings); and Poisson CIs ignore overdispersion.

## 2026-12-08 (round 3)

* Data check: Canmore bulk maritime layer has positions but no dates, record pages behind a WAF; NMHR (England) no bulk download; UKHO via EMODnet 1,218 dated wrecks 1750-1913; WIID 13,035 records 1750-1913, 502 with coordinates; time of day almost never recorded.
* Lifeboat stations fetched from Wikipedia (src/fetch_lifeboats.py): 404 pages, 301 with year <= 1898 and coordinates.
* Round 3 hazard and placebo lists audited year-blind; Hoyle, Burbo, Haisborough, Scroby, Carr dropped for unknown lightships.
* PREREGISTRATION_ROUND3.md written before any round-3 split by period. sha256 prefix: c9933023f904bca9 (18:59 EST).
* Corrected a descriptive count in the round 3 pre-registration (UKHO pre-1850: 99, not 111) before any analysis; new sha256 prefix: a663560f210abdd3 (19:00 EST).
* Round 3 results (src/round3.py): R1 Irish on-hazard 0.85 (0.46-1.57) fail, K3 underpowered (27 pre); R2 Irish off 1.34 (0.42-4.25) fail; K1 Irish placebo 1.07 pass (157 events); K2 GB placebo 1.14 pass (131); K4 pass; R3 night: groundings long nights 1.18, short nights 0.53, ratio 2.25 (1.35-3.74), fail in the wrong direction; R4 lifeboat opening 1.02 (0.89-1.16), no reporting rise; R5 coast estimate 1.005 with and without lifeboat control, pass; R6 GB re-analysis 1.03 (0.53-2.00), at sea 1.94 (0.81-4.68), 15 of 19 hazards rose.
* Exploratory after results (src/round3_exploratory.py): short-night navigational groundings 0.59 (0.40-0.87) absolute, driven-ashore flat; single 12 h cut 0.71 (0.54-0.93). Daymark reading is post hoc.

## 2026-12-08 (round 4)

* Held-out sample built (src/locate_heldout.py): Wikipedia entries never located in rounds 1-3, placed by gazetteer names in text; two year-blind audits (47/50, errors all generic one-word names, then excluded); 8,011 entries, 1,564 navigational groundings with a month; 61 in short-night months in treated windows.
* PREREGISTRATION_ROUND4.md written before any round-4 split by period. sha256 prefix: 844d1c5b779efc53 (20:00 EST).
* Round 4 results (src/round4.py): D1 long vs short 0.68 (0.18-2.54) fail; D2 short nights 1.12 (0.34-3.69) fail; D3 long nights 0.76 (0.46-1.24) fail; G1 driven 0.50 pass; G2 at sea 0.63 pass; G3 placebo pass; G4 380 treated groundings pass. Secondary: pooled short 0.65 (0.45-0.94, mostly round-3 weight); focal >=30 m 0.92 vs <30 m 0.57 (wrong way for daymark). Round 3 summer drop did not replicate.

## 2026-12-09: presentation

* README rewritten to lead with the answer; round-by-round tables moved to ROUNDS.md.
* New src/story.py: animated map (figures/hero_lighting.gif), four-round summary, landmark figure (real Tuskar entries), social preview.
* src/figures.py restyled to the same palette, with % change axes and plain labels. No numbers changed.
