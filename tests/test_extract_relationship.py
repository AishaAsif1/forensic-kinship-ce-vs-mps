"""
tests/test_family1_relationships.py

Purpose
-------
This test module validates the correctness and robustness of the
`extract_relationship()` function using Family Configuration 1.

The tests cover:
1) Correct relationship classification for known person pairs.
2) Proper exception handling for invalid inputs.
3) Defensive behavior when identifiers are identical or missing.

Context
-------
- `extract_relationship()` is the core algorithm that determines kinship
  relationships between two individuals using the family tree structure.
- Family configurations (e.g., family1_config) define:
    - person objects
    - partnerships
    - parent/child relationships
- The expected outputs used here are taken directly from the project
  specification and demo examples, ensuring alignment with grading criteria.

These tests are written using `pytest` conventions.
"""

from analyze_family_tree import extract_relationship, NoSuchPersonError, IdenticalPersonError
import family1_config as family_config


def test_family1_expected_relationships():
    """
    Tests a set of known person-pair relationships for Family 1.

    Each test case consists of:
    - ID of person A
    - ID of person B
    - Expected kinship relationship label (string)

    The expected outputs are derived from the example relationships
    explicitly provided in the project documentation/demo.

    This test ensures:
    - Correct traversal of the family tree
    - Correct identification of common ancestors
    - Correct classification of relationships such as:
        - unrelated
        - first cousins
        - cousins once removed
        - uncle/niece relationships
        - great-uncle/great-nephew relationships
    """
    # Format: (person_A_ID, person_B_ID, expected_relationship)
    tests = [
        ("T19_F1_XX16", "T19_F1_XY24", "unrelated"),
        ("T19_F1_XX19", "T19_F1_XX18", "unrelated"),
        ("T19_F1_XY22", "T19_F1_XX18", "first_cousins"),
        ("T19_F1_XY24", "T19_F1_XX18", "first_cousins_once_removed"),
        ("T19_F1_XY24", "T19_F1_XY15", "greatuncle_greatnephew"),
        ("T19_F1_XX46", "T19_F1_XY15", "uncle_niece"),
    ]

    # Run each test case and verify the extracted relationship.
    for a, b, expected in tests:
        got = extract_relationship(a, b, family_config)

        # Fail with a descriptive error message if mismatch occurs.
        assert got == expected, f"{a}, {b}: expected {expected}, got {got}"


def test_identical_person_raises():
    """
    Ensures that passing the same person ID for both arguments
    raises an IdenticalPersonError.

    Why this test exists:
    - A person cannot have a relationship with themselves in this model.
    - This check prevents meaningless or undefined comparisons.
    - The exception enforces correct API usage.

    Expected behavior:
    - extract_relationship() raises IdenticalPersonError
    """
    try:
        extract_relationship("T19_F1_XX16", "T19_F1_XX16", family_config)

        # If no exception is raised, the test must fail explicitly.
        assert False, "Expected IdenticalPersonError"

    except IdenticalPersonError:
        # Correct behavior: exception was raised.
        assert True


def test_missing_person_raises():
    """
    Ensures that providing an ID that does not exist in the family
    configuration raises a NoSuchPersonError.

    Why this test exists:
    - Family configurations are finite and explicitly defined.
    - Passing an unknown ID should fail fast rather than produce
      incorrect or misleading results.
    - This protects the algorithm from silently ignoring invalid inputs.

    Expected behavior:
    - extract_relationship() raises NoSuchPersonError
    """
    try:
        extract_relationship("T19_F1_XX16", "T19_F1_XY99", family_config)

        # If execution reaches here, the expected exception was NOT raised.
        assert False, "Expected NoSuchPersonError"

    except NoSuchPersonError:
        # Correct behavior: exception was raised.
        assert True
