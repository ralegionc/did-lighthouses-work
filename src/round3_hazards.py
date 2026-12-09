"""Round 3 inputs, fixed before any round-3 count was split by period.

IRL_LIT: Irish hazards with a light on or marking them, first lit 1765-1898
(Rowlett table years; Coningbeg from Wikipedia "Lightvessels in Ireland").
Matched in the Irish Wreck Inventory "Place of Loss" field, an independent
compilation (Bourke, Larn & Larn, Lloyd's List and others).
IRL_PLACEBO / GB_PLACEBO: hazards never lit before 1914; pseudo-dates every
10 years 1780-1890, dropped when a light within 10 km was first lit inside
the 31-year window. Positions from the Wikipedia API (src/round3_geo.py).
`ex` patterns come from a year-blind audit of hits.
"""

IRL_LIT = [
    # name, first lit, regex, exclusion
    ("South Rock", 1797, r"South Rock", r"Wexford|Tusk[ae]r|Cork"),
    ("Kish Bank", 1811, r"\bKish\b", None),
    ("Tuskar Rock", 1815, r"Tusk[ae]r", None),
    ("Coningbeg / Saltees", 1824, r"Saltee|Coningbeg|Conningbeg|Coninbeg", None),
    ("Haulbowline (Carlingford)", 1824, r"Haulbowline", r"Cork|Queenstown|Cobh|Cove"),
    ("Skelligs", 1826, r"Skellig", None),
    ("Maidens", 1829, r"Maidens", None),
    ("Tory Island", 1832, r"Tory Island|\bTory\b", None),
    ("Eagle Island", 1835, r"Eagle Island", None),
    ("Slyne Head", 1836, r"Slyne Head", None),
    ("Roancarrigmore", 1847, r"Roancarrig", None),
    ("Fastnet", 1854, r"Fastnet", None),
    ("Beeves Rock", 1855, r"Beeves", None),
    ("Rathlin O'Birne", 1856, r"Rathlin O.?Birne|Rathlin O.?Beirne", None),
    ("Rockabill", 1860, r"Rockabill", None),
    ("Bull Rock", 1864, r"Bull Rock", r"North Bull|Carlingford"),
    ("Calf Rock", 1866, r"Calf Rock", r"Cow and Calf"),
    ("Inishtearaght / Blaskets", 1870, r"Tearaght|Blasket", None),
    ("Ballagh Rocks", 1875, r"Ballagh Rock", None),
    ("Straw Island", 1878, r"Straw Island", None),
    ("Muglins / Dalkey Island", 1880, r"Muglins|Dalkey Island", None),
]

IRL_PLACEBO = [
    ("Clogher Head", r"Clogher Head", None),
    ("Bray Head", r"Bray Head", r"Valentia|Kerry|Derrynane"),
    ("Lambay Island", r"Lambay", None),
    ("Carnsore Point", r"Carnsore", None),
    ("Malin Head", r"Malin Head", None),
    ("Achill Head", r"Achill Head", None),
    ("Kerry Head", r"Kerry Head", None),
    ("Helvick Head", r"Helvick", None),
    ("Power Head", r"Power Head", None),
    ("Cahore Point", r"Cahore", None),
    ("Crow Head", r"Crow Head", None),
    ("Toe Head", r"Toe Head", r"Mayo"),
    ("Ballyshannon Bar", r"Ballyshannon", None),
    ("Wexford Bar", r"Wexford Bar|Bar of Wexford", None),
    ("Splaugh Rock", r"Splaugh", None),
]

GB_PLACEBO = [
    ("Manacles", r"Manacles", None),
    ("Doom Bar", r"Doom ?Bar|Dunbar Sand", None),
    ("Black Middens", r"Black Middens", None),
    ("Brisons", r"Brisons", None),
    ("Runnelstone", r"Runnel ?Stone|Rundle ?Stone", None),
    ("Kimmeridge Ledges", r"Kimmeridge", None),
    ("Chesil Beach", r"Chesil|Chesel", None),
    ("Mixon", r"\bMixon\b|Selsey Bill", r"Bristol Channel|Mumbles|Owers"),
    ("Herd Sand", r"Herd Sand", None),
    ("Gilstone", r"Gilstone", None),
    ("Crim Rocks", r"\bCrim\b", None),
    ("Rattray Briggs", r"Rattray", None),
    ("Stags (Lizard)", r"\bthe Stags\b", None),
]

PSEUDO_YEARS = list(range(1780, 1891, 10))
# Dropped before any count: Hoyle Bank, Burbo Bank (Liverpool lightships not in
# the site table), Haisborough and Scroby Sands (Norfolk lightships of unknown
# date), Carr Rocks (North Carr lightship 1887). Positions for Achill Head,
# Power Head, Cahore Point, Toe Head, Splaugh Rock and Herd Sand were entered
# by hand (no Wikipedia coordinates), to about 1 km.
EXTRA_LIGHTSHIPS = [("Kish LV", 1811, 53.3108, -5.9257), ("Coningbeg LV", 1824, 52.042, -6.648)]

# Irish lights with no coordinates in the light table that sit within about
# 12 km of a placebo hazard; positions entered by hand to about 1 km.
EXTRA_LIGHTS = [("Drogheda ranges", 1842, 53.720, -6.250), ("Dursey Point", 1882, 51.580, -10.230),
                ("Inishtrahull", 1813, 55.431, -7.240), ("Tory Island", 1832, 55.274, -8.249),
                ("Rathlin O'Birne", 1856, 54.664, -8.832), ("Fastnet", 1854, 51.389, -9.603)]

# Place of Loss qualifiers meaning "near / off / bearing from" the named place.
OFF = (r"\boff\b|offshore|\d\s*(?:miles?|M|nm|leagues?|km)\b|\bmiles?\b|\bleagues?\b|between|\bnear\b|"
       r"close to|vicinity|bearing|\binside\b|\boutside\b|\b[NSEW]{1,3}(?: by [NSEW])? of\b|\bof\s*$|"
       r"en route|towards|\bfrom\b|approach")
