from analyze_family_tree import extract_relationship
import family3_config as fam


def test_family3_full_siblings():
    # children of (XYU1, XXU2): XY09 and XYU5
    assert extract_relationship("T19_F2_XY09", "T19_F2_XYU5", fam) == "full_siblings"


def test_family3_first_cousins_once_removed():
    # XY04 is child of XYU5 (grandchild of top couple),
    # XX02 is child of XYU3 (child of top couple)
    # => first cousins once removed
    assert extract_relationship("T19_F2_XY04", "T19_F2_XX02", fam) == "first_cousins_once_removed"


def test_family3_second_cousins():
    # XX01 is child of XX02, so XY04 and XX01 become second cousins
    assert extract_relationship("T19_F2_XY04", "T19_F2_XX01", fam) == "second_cousins"
