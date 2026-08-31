"""
analyze_family_tree.py

This module provides functionality to determine the family relationship
between two individuals given a family tree configuration.

The main entry point is extract_relationship(), which uses tree traversal
and ancestor distance analysis to classify kinship relationships such as
siblings, cousins, removed cousins, uncle/aunt relations, and more.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple
from collections import deque

from kinship.family_tree import person, male_person, female_person, partnership


class NoSuchPersonError(Exception):
    """Raised when one or both IDs do not exist in the family tree."""
    pass


class IdenticalPersonError(Exception):
    """Raised when the same person ID is provided for both arguments."""
    pass


def _people_by_id(family_config) -> Dict[str, person]:
    """
    Builds a mapping: sample_id -> person object using partnership.traverse().
    """
    if not hasattr(family_config, "start_person"):
        raise ValueError("family_config must define start_person")

    visit_nodes, _ = partnership.traverse(
        family_config.start_person,
        start_level=0,
        is_verbose=False,
        is_level_sort=False,
    )
    out: Dict[str, person] = {}
    for vn in visit_nodes:
        if vn.person_ref is not None and vn.person_ref.name is not None:
            out[vn.person_ref.name] = vn.person_ref
    return out


def _parents(p: person) -> List[person]:
    ps = p.child_backref
    if ps is None:
        return []
    res = []
    if ps.parents.mother is not None:
        res.append(ps.parents.mother)
    if ps.parents.father is not None:
        res.append(ps.parents.father)
    return res


def _ancestor_distances(p: person) -> Dict[person, int]:
    """
    Returns distances (generations upward):
      p -> 0
      parent -> 1
      grandparent -> 2
      etc.
    """
    dist: Dict[person, int] = {p: 0}
    q = deque([p])

    while q:
        cur = q.popleft()
        d = dist[cur]
        for par in _parents(cur):
            if par not in dist:
                dist[par] = d + 1
                q.append(par)

    return dist


def _shared_parents(a: person, b: person) -> bool:
    """
    True if a and b have the same mother AND the same father.
    """
    pa = a.child_backref
    pb = b.child_backref
    if pa is None or pb is None:
        return False
    return (
        pa.parents.mother is not None
        and pa.parents.father is not None
        and pa.parents.mother == pb.parents.mother
        and pa.parents.father == pb.parents.father
    )


def _child_word(p: person, male_word: str, female_word: str) -> str:
    if isinstance(p, male_person):
        return male_word
    if isinstance(p, female_person):
        return female_word
    return male_word


def extract_relationship(person_id_a: str, person_id_b: str, family_config) -> str:
    """
    Determines the family relationship category between two persons by ID.

    Returns:
      A relationship string such as:
      - "father_son", "mother_daughter"
      - "full_siblings"
      - "grandfather_granddaughter", "greatgrandmother_greatgrandson"
      - "uncle_niece", "aunt_nephew"
      - "greatuncle_greatnephew", "greataunt_greatniece"
      - "first_cousins", "first_cousins_once_removed", ...
      - "second_cousins", "second_cousins_twice_removed", ...
      - "unrelated" or "unrecognized"
    """
    people = _people_by_id(family_config)

    a = people.get(person_id_a)
    b = people.get(person_id_b)

    if a is None or b is None:
        raise NoSuchPersonError(f"One or both IDs not found: {person_id_a}, {person_id_b}")

    if person_id_a == person_id_b:
        raise IdenticalPersonError(f"Identical IDs provided: {person_id_a}")

    dist_a = _ancestor_distances(a)
    dist_b = _ancestor_distances(b)

    # --- Parent/Child (canonical: parent first)
    if a in dist_b and dist_b[a] == 1:
        # a is parent of b
        if isinstance(a, male_person):
            return "father_" + _child_word(b, "son", "daughter")
        else:
            return "mother_" + _child_word(b, "son", "daughter")

    if b in dist_a and dist_a[b] == 1:
        # b is parent of a
        if isinstance(b, male_person):
            return "father_" + _child_word(a, "son", "daughter")
        else:
            return "mother_" + _child_word(a, "son", "daughter")

    # Full siblings
    if _shared_parents(a, b):
        return "full_siblings"

    # Grand / Greatgrand (canonical: ancestor first)
    if a in dist_b and dist_b[a] in (2, 3):
        d = dist_b[a]
        if d == 2:
            if isinstance(a, male_person):
                return "grandfather_" + _child_word(b, "grandson", "granddaughter")
            else:
                return "grandmother_" + _child_word(b, "grandson", "granddaughter")
        if d == 3:
            if isinstance(a, male_person):
                return "greatgrandfather_" + _child_word(b, "greatgrandson", "greatgranddaughter")
            else:
                return "greatgrandmother_" + _child_word(b, "greatgrandson", "greatgranddaughter")

    if b in dist_a and dist_a[b] in (2, 3):
        d = dist_a[b]
        if d == 2:
            if isinstance(b, male_person):
                return "grandfather_" + _child_word(a, "grandson", "granddaughter")
            else:
                return "grandmother_" + _child_word(a, "grandson", "granddaughter")
        if d == 3:
            if isinstance(b, male_person):
                return "greatgrandfather_" + _child_word(a, "greatgrandson", "greatgranddaughter")
            else:
                return "greatgrandmother_" + _child_word(a, "greatgrandson", "greatgranddaughter")

    #Closest common ancestor for uncle/aunt/cousins
    common = set(dist_a.keys()) & set(dist_b.keys())
    if not common:
        return "unrelated"

    # pick best common ancestor by minimizing (max distance, total distance)
    best = None
    best_key = None
    for anc in common:
        da = dist_a[anc]
        db = dist_b[anc]
        key = (max(da, db), da + db)
        if best_key is None or key < best_key:
            best_key = key
            best = (anc, da, db)

    _, da, db = best

    # Uncle/Aunt (older generation is distance 1, younger is distance 2)
    def uncle_aunt(older: person, younger: person) -> str:
        if isinstance(older, male_person):
            return "uncle_" + _child_word(younger, "nephew", "niece")
        else:
            return "aunt_" + _child_word(younger, "nephew", "niece")

    def great_uncle_aunt(older: person, younger: person) -> str:
        if isinstance(older, male_person):
            return "greatuncle_" + _child_word(younger, "greatnephew", "greatniece")
        else:
            return "greataunt_" + _child_word(younger, "greatnephew", "greatniece")

    if (da, db) == (1, 2):
        return uncle_aunt(a, b)
    if (da, db) == (2, 1):
        return uncle_aunt(b, a)

    if (da, db) == (1, 3):
        return great_uncle_aunt(a, b)
    if (da, db) == (3, 1):
        return great_uncle_aunt(b, a)

    # Cousins (support 1st/2nd cousins, removed up to twice)
    if da >= 2 and db >= 2:
        degree = min(da, db) - 1     # 2->1st, 3->2nd
        removed = abs(da - db)       # 0,1,2,...

        if degree in (1, 2) and removed in (0, 1, 2):
            base = "first_cousins" if degree == 1 else "second_cousins"
            if removed == 0:
                return base
            if removed == 1:
                return base + "_once_removed"
            if removed == 2:
                return base + "_twice_removed"

    # Related but not in the required set
    return "unrecognized"
