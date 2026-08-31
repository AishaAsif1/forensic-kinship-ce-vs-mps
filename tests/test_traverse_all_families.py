"""
tests/test_traverse.py

Purpose
-------
This test module validates that the family tree traversal implemented in
`kinship.family_tree.partnership.traverse()` produces a consistent and well-wired
set of visited people for multiple family configurations.

What this test checks (high-level)
----------------------------------
For each provided family configuration module (family1_config, family2_config, ...):
1) Start traversal from config.start_person (the designated entry/root person).
2) Collect every visited person's "ID" (here: person_ref.name).
3) Assert that no ID appears more than once.

Why this matters
----------------
- The family tree is represented as a graph (parents, children, and partners).
- Graph traversal can easily revisit the same node through different paths if the tree
  is wired incorrectly (duplicate person objects that share the same name), OR if the
  configuration accidentally includes the same person multiple times.
- The traverse() method itself uses a visited set to prevent revisits; however, if the
  configuration creates *distinct person objects with the same name*, the logic of
  equality/hash (based on name) and wiring assumptions may behave unexpectedly.
- This test ensures each family configuration is clean: each person ID is unique and
  the structure is not duplicated.

Note:
-----
These tests do NOT verify correctness of levels or relationship labels.
They only verify that traversal returns a unique set of people per config.
"""

from kinship.family_tree import partnership
import family1_config as f1
import family2_config as f2
import family3_config as f3
import family45_config as f45


def _check(config):
    """
    Helper function to validate traversal uniqueness for a single family config.

    Parameters
    ----------
    config : module
        A family configuration module that must expose:
        - start_person: the root/entry person for traversal (a `person` object)

    What it does
    ------------
    1) Calls partnership.traverse(config.start_person, is_verbose=False)
       - is_verbose=False prevents printing debug visit logs during test runs.
    2) Extracts each visited person's ID from the returned visit_node list.
       - Here "ID" is assumed to be vn.person_ref.name (string).
    3) Ensures there are no duplicates by comparing:
       - len(ids) vs len(set(ids))

    Assertion
    ---------
    Raises an AssertionError if duplicates are detected, with a clear message:
    "Duplicate person IDs found (tree not wired correctly)"

    Why duplicates indicate a problem
    --------------------------------
    Duplicate IDs usually mean one of these happened in the config:
    - The same person name is reused for two different logical individuals.
    - The same person object is created twice and attached in different places.
    - The tree was wired with repeated nodes causing inconsistent representation.

    This is a structural integrity test: it checks the family config quality.
    """
    # Traverse the family graph starting from the configuration's start_person.
    # traverse() returns:
    #   - nodes: list of visit_node objects (unique persons visited)
    #   - _: lowest_node (not needed for this test)
    nodes, _ = partnership.traverse(config.start_person, is_verbose=False)

    # Collect the "ID" for each visited person.
    # In this project, person.name is treated as a unique identifier.
    ids = [vn.person_ref.name for vn in nodes]

    # If there are any duplicates, set(ids) will be smaller than ids list.
    # This test fails fast to highlight mis-wired configurations.
    assert len(ids) == len(set(ids)), "Duplicate person IDs found (tree not wired correctly)"


def test_traverse_family1():
    """
    Verifies traversal uniqueness for family configuration #1.

    Pass criteria:
    - Traversal visits each person exactly once (unique IDs).
    """
    _check(f1)


def test_traverse_family2():
    """
    Verifies traversal uniqueness for family configuration #2.

    Pass criteria:
    - Traversal visits each person exactly once (unique IDs).
    """
    _check(f2)


def test_traverse_family3():
    """
    Verifies traversal uniqueness for family configuration #3.

    Pass criteria:
    - Traversal visits each person exactly once (unique IDs).
    """
    _check(f3)


def test_traverse_family45():
    """
    Verifies traversal uniqueness for family configuration #4/5 (combined config module).

    Pass criteria:
    - Traversal visits each person exactly once (unique IDs).

    Note:
    - The name suggests this module may represent two related scenarios or a combined tree.
      The same uniqueness rule still applies.
    """
    _check(f45)
