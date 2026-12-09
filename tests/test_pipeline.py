import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from parse_wp_wrecks import classify, loss_sentence, items, date_from  # noqa: E402
import build_panel as bp  # noqa: E402
from locate_wrecks import REGION_RE, SHIP_RE  # noqa: E402


@pytest.mark.parametrize("text,label", [
    ("The ship was driven ashore at Ramsgate, Kent", "stranding"),
    ("The brig struck the Tuskar Rock and was wrecked", "stranding"),
    ("The ship ran aground on the Knock Sand", "stranding"),
    ("The ship foundered in the North Sea off Cromer", "foundered"),
    ("The smacks collided off Lowestoft, Suffolk", "collision"),
    ("The steamship caught fire at Leith", "fire"),
    ("The ship departed from Cork for Falmouth", "other"),
    ("The ship struck a rock and sank at Donaghadee", "stranding"),
])
def test_classify(text, label):
    assert classify(text) == label


def test_loss_sentence_drops_voyage_and_refs():
    d = ("The ship was wrecked at [[St. Ives, Cornwall|St. Ives]].<ref name=x>{{cite}}</ref> "
         "She was on a voyage from [[Bristol]] to [[Cork]].")
    s = loss_sentence(d)
    assert "voyage" not in s and "ref" not in s and "St. Ives" in s


def test_items_and_dates():
    text = "==3 March==\n{{shipwreck list item\n|ship=''A''\n|desc=The ship sank.\n}}\n"
    got = list(items(text))
    assert len(got) == 1
    assert date_from(got[0][0], "List of shipwrecks in March 1840") == (1840, 3, 3)


def test_ship_and_region_filters():
    assert SHIP_RE.search("HMS Victory") and SHIP_RE.search("Alabama (1862 ship)")
    assert REGION_RE.match("Channel Islands") and REGION_RE.match("River Thames")
    assert REGION_RE.match("County Cork") and not REGION_RE.match("Beachy Head")


def toy_sites():
    # three sites on a line, 50 km apart; site 1 lit 1820, others later
    return pd.DataFrame(dict(site=[0, 1, 2], first_lit=[1900.0, 1820.0, 1880.0],
                             x=[0.0, 50_000.0, 100_000.0], y=[0.0, 0.0, 0.0]))


def test_stack_controls_are_not_yet_lit_and_far():
    st = bp.stacks(toy_sites(), 10, t_min=1765, t_max=1898)
    by_site = {s: c for _, s, T, c in st}
    assert set(by_site[1]) == {0, 2}          # both lit after 1835 and 50 km away
    assert 1 not in by_site[2]                 # 1820 site is not a control for 1880


def test_stack_excludes_neighbour_lit_in_window():
    S = toy_sites()
    S.loc[len(S)] = dict(site=3, first_lit=1825.0, x=55_000.0, y=0.0)  # 5 km from site 1
    st = bp.stacks(S, 10, t_min=1765, t_max=1898)
    assert all(s != 1 for _, s, _, _ in st)


def test_poisson_recovers_planted_effect():
    """Synthetic panel: strandings drop 40% at treated sites after lighting,
    at-sea losses unchanged. The DDD must recover ~0.6."""
    from analysis import eff, fit
    rng = np.random.default_rng(0)
    rows = []
    for stack in range(40):
        T = 1800 + stack
        for site in range(stack * 10, stack * 10 + 8):
            treated = int(site == stack * 10)
            base = rng.gamma(2, 1.5)
            for y in range(T - 15, T + 16):
                if y == T:
                    continue
                post = int(y > T)
                for mech, strand in [("strand", 1), ("at_sea", 0)]:
                    lam = base * (2.5 if strand else 1.0) * (1 + 0.01 * (y - 1800))
                    if treated and post and strand:
                        lam *= 0.6
                    rows.append(dict(stack=stack, site=site, year=y, mech=mech, strand=strand,
                                     treated=treated, post=post, n=rng.poisson(lam)))
    P = pd.DataFrame(rows)
    P["tp"] = P.treated * P.post
    P["tp_strand"] = P.tp * P.strand
    e = eff(fit(P), "tp_strand")
    assert 0.5 < e["irr"] < 0.72
    assert e["hi"] < 1


def test_round2_pooled_and_events():
    import pandas as pd
    from round2 import events, pooled
    w = pd.DataFrame({"year": [1800, 1801, 1820, 1821, 1822, 1820],
                      "loss": ["ran aground on the Foo Sand"] * 5 + ["foundered off the Foo Sand"],
                      "cls": ["strand"] * 5 + ["at_sea"]})
    den = pd.DataFrame({"strand": [10] * 60, "at_sea": [5] * 60}, index=range(1780, 1840))
    E = events(w, den, [("Foo", 1810, r"Foo Sand", None)])
    assert E.strand_pre.iloc[0] == 2 and E.strand_post.iloc[0] == 3 and E.at_sea_post.iloc[0] == 1
    assert abs(pooled(E, "strand")["ratio"] - 1.5) < 1e-9


def test_night_hours_and_glm_post():
    import numpy as np
    import pandas as pd
    from round3 import glm_post, night_hours
    nh = night_hours(np.array([50.0, 60.0, 50.0]), np.array([12, 12, 6]))
    assert 15.5 < nh[0] < 16.5 and nh[1] > 17.5 and 7.5 < nh[2] < 8.5
    rng = np.random.default_rng(0)
    rows = []
    for h in range(40):
        for post in (0, 1):
            d = 100.0 * (1.5 if post else 1)
            rows.append(dict(hazard=f"h{h}", post=post, d=d, n=rng.poisson(5 * d / 100 * (0.5 if post else 1))))
    r = glm_post(pd.DataFrame(rows))
    assert 0.38 < r["irr"] < 0.65 and r["hi"] < 1


def test_round4_prep_bins_and_kinds():
    import pandas as pd
    from round4 import prep
    df = pd.DataFrame(dict(year=[1850] * 4, month=[6, 12, 6, 3], lat=[50.0] * 4,
                           mechanism=["stranding", "stranding", "foundered", "stranding"],
                           loss=["The ship ran aground on the Goodwin Sands", "The ship was driven ashore at Deal",
                                 "The ship foundered off Deal", "The ship was wrecked at Deal"]))
    p = prep(df)
    assert list(p.kind) == ["navigational", "driven", "at_sea", "other_strand"]
    assert list(p.bin) == ["short", "long", "short", "mid"]
