from analyze_family_tree import extract_relationship
import family45_config as fam


def test_family45_full_siblings():
    # Children of (T19_F3_XX20, T19_F3_XY21): XX23 and XX25 are full siblings
    assert extract_relationship("T19_F3_XX23", "T19_F3_XX25", fam) == "full_siblings"


def test_family45_first_cousins_1():
    # XY24 is child of XX23; XX26 is child of XX25 => first cousins
    assert extract_relationship("T19_F3_XY24", "T19_F3_XX26", fam) == "first_cousins"


def test_family45_first_cousins_2():
    # XY24 is child of XX23; XX04 is child of XYU3
    # XX23 and XYU3 are siblings => their children are first cousins
    assert extract_relationship("T19_F3_XY24", "T19_F3_XX04", fam) == "first_cousins"
