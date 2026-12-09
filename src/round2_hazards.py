"""Round 2 hazard list: lights placed on (or marking) a named hazard, none of
which were used in round 1, plus never-lit hazards as placebos.

Years: rock and island lights from the round-1 Rowlett table (first_lit);
lightship stations from Wikipedia text, quoted in PREREGISTRATION_ROUND2.md.
`ex` removes other places sharing the name; the exclusions come from a
year-blind audit of up to 10 random hits per hazard (2026-12-08).
"""

LIT = [
    # name, first lit, regex, exclusion, kind
    ("Owers", 1788, r"\bOwers\b", r"Lemon and Owers|Leman and Ower|Norfolk", "lightship"),
    ("Newarp", 1790, r"Newarp", None, "lightship"),
    ("Pladda", 1790, r"Pladda", r"Pladdalug|Pladda \(", "tower"),
    ("Pentland Skerries", 1794, r"Pentland Skerries|Muckle Skerry", None, "tower"),
    ("Mumbles", 1794, r"Mumbles", None, "tower"),
    ("Goodwin Sands", 1795, r"Goodwin", None, "lightship"),
    ("Long Sand", 1802, r"Long Sand|Longsand|Sunk Sand|Sunk Light", None, "lightship"),
    ("Inchkeith", 1804, r"Inchkeith", None, "tower"),
    ("Kish Bank", 1811, r"\bKish\b", None, "lightship"),
    ("Lundy", 1820, r"Lundy", r"Lundyfoot", "tower"),
    ("Bardsey", 1821, r"Bardsey", None, "tower"),
    ("Coningbeg", 1824, r"Coningbeg|Conningbeg|Coninbeg", None, "lightship"),
    ("Maidens", 1829, r"\bMaidens\b", r"Ayrshire", "tower"),
    ("Tory Island", 1832, r"Tory Island", None, "tower"),
    ("Barra Head", 1833, r"Barra Head|Berneray", None, "tower"),
    ("Eagle Island", 1835, r"Eagle Island", None, "tower"),
    ("Mouse", 1838, r"\bthe Mouse\b|Mouse Sand|Mouse Light",
     r"West Mouse|Middle Mouse|East Mouse|Anglesey|Liverpool Bay|Holyhead|Irish Sea", "lightship"),
    ("South Bishop", 1839, r"South Bishop|Bishops? and (?:his )?Clerks", r"Nantucket|North Bishop", "tower"),
    ("Kentish Knock", 1840, r"Kentish Knock", None, "lightship"),
    ("Coquet Island", 1841, r"Coquet", None, "tower"),
    ("Seven Stones", 1841, r"Seven Stones|Sevenstones", None, "lightship"),
    ("Covesea Skerries", 1846, r"Covesea|Halliman", None, "tower"),
    ("Tongue", 1847, r"\bthe Tongue\b|Tongue Sand|Tongue Light", None, "lightship"),
    ("Roancarrigmore", 1847, r"Roancarrig", None, "tower"),
    ("Girdler", 1848, r"Girdler", None, "lightship"),
    ("Sanda", 1850, r"\bSanda\b", r"Sanda \(", "tower"),
    ("Rathlin O'Birne", 1856, r"Rathlin O'Birne|Rathlin O.Beirne", None, "tower"),
    ("Out Skerries", 1858, r"Out Skerries|Bound Skerry", None, "tower"),
    ("Godrevy", 1859, r"Godrevy|\b[Tt]he Stones\b", r"Godrevy Cove", "tower"),
    ("Varne", 1860, r"\bVarne\b", None, "lightship"),
    ("Monach Isles", 1864, r"Monach|Heisker", r"Monachai|Corsica|Monachi\b", "tower"),
    ("Bull Rock", 1864, r"Bull Rock", r"North Bull|Nova Scotia|St\. Mary", "tower"),
    ("Calf Rock", 1866, r"Calf Rock", r"Cow and Calf", "tower"),
    ("Charston Rock", 1868, r"Charston", None, "tower"),
    ("Royal Sovereign", 1875, r"Sovereign Shoal", None, "lightship"),
    ("St Tudwal's", 1877, r"Tudwal", None, "tower"),
    ("Muglins", 1880, r"Muglins", None, "tower"),
    ("Fidra", 1885, r"Fidra", None, "tower"),
    ("Oxcars", 1886, r"Oxcars|Ox Cars", None, "tower"),
    ("Sule Skerry", 1895, r"Sule Skerry", None, "tower"),
]

# Never lit before 1914 (buoys or nothing). Pseudo-dates every 10 years
# 1780-1890 make the placebo events. Shingles was dropped in the audit (it
# lies beside the Needles light).
PLACEBO = [
    ("Manacles", r"Manacles", None),
    ("Doom Bar", r"Doom ?Bar|Dunbar Sand", None),
    ("Black Middens", r"Black Middens", None),
    ("Brisons", r"Brisons", None),
    ("Runnelstone", r"Runnel ?Stone|Rundle ?Stone", None),
]
PSEUDO_YEARS = list(range(1780, 1891, 10))
# placebo hazard positions (Wikipedia coordinates); a pseudo-event is dropped
# if a real light within 10 km was first lit inside its 31-year window
PLACEBO_XY = {"Manacles": (50.04462, -5.04616), "Doom Bar": (50.5625, -4.94),
              "Black Middens": (55.0123, -1.4217), "Brisons": (50.12039, -5.72229),
              "Runnelstone": (50.03, -5.675)}

# lightship stations added to the coast panel (P4): sourced year and position
LIGHTSHIP_SITES = [
    # name, year, lat, lon, source of year
    ("Nore LV", 1732, 51.475, 0.777778, "Wikipedia: Nore"),
    ("Dudgeon LV", 1736, 53.258333, 1.225, "Wikipedia: Lightvessel stations of Great Britain"),
    ("Goodwin LV", 1795, 51.273611, 1.508333, "Wikipedia: Goodwin Sands"),
    ("Sunk LV", 1802, 51.826389, 1.511111, "Wikipedia: Thames Estuary"),
    ("Kentish Knock LV", 1840, 51.666667, 1.616667, "Wikipedia: Kentish Knock; Thames Estuary"),
    ("Seven Stones LV", 1841, 50.0603, -6.07228, "Wikipedia: Seven Stones Reef"),
    ("Tongue LV", 1847, 51.510833, 1.384722, "Wikipedia: Thames Estuary"),
    ("Varne LV", 1860, 51.02092, 1.39793, "Wikipedia: Varne Bank"),
    ("Royal Sovereign LV", 1875, 50.72333, 0.435498, "Wikipedia: Royal Sovereign Lighthouse"),
]
