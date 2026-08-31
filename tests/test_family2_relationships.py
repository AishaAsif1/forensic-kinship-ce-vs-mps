from analyze_family_tree import extract_relationship
import family2_config as fam


def test_family2_parent_child():
    # XX32 + XYU1 are parents of XX28
    assert extract_relationship("T19_F1_XYU1", "T19_F1_XX28", fam) in ("father_daughter", "mother_daughter")
    assert extract_relationship("T19_F1_XX32", "T19_F1_XX28", fam) in ("father_daughter", "mother_daughter")


def test_family2_siblings():
    # XX28 and XX30 are sisters (full siblings)
    assert extract_relationship("T19_F1_XX28", "T19_F1_XX30", fam) == "full_siblings"


def test_family2_grandparent():
    # XX32 is grandparent of XY26
    rel = extract_relationship("T19_F1_XX32", "T19_F1_XY26", fam)
    assert rel in ("grandmother_grandson", "grandfather_grandson", "grandmother_granddaughter", "grandfather_granddaughter")
