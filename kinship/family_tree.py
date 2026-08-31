from __future__ import annotations

from dataclasses import dataclass
from typing import List, Set, Tuple, Callable, Optional
from collections import deque


class partnership:
    """
    Represents a parental partnership node in the family tree.

    Why this exists:
    - Instead of directly storing "mother" and "father" on each child, the system uses
      a partnership object to group:
        1) the two parents (mother + father)
        2) the list of children produced by that partnership

    This gives a clean structure for:
    - multiple children under the same couple
    - traversing up (to parents) and down (to children)
    - traversing sideways (to partners) through the partnership node

    Key fields:
    - name: optional label for debugging/printing (e.g., "P1", "Ali+Sara", etc.)
    - is_verbose: if True, traversal methods can print debug information
    - parents: a partnership_pair holding (mother, father)
    - children: list of person objects that are children of this partnership
    """

    def __init__(self, name: str = None, is_verbose: bool = False):
        """
        Initializes an empty partnership node.

        Parameters:
        - name: Optional label used for debugging/printing.
        - is_verbose: Enables extra printing in some methods.

        Creates:
        - self.parents as an empty partnership_pair (mother=None, father=None)
        - self.children as an empty list (no children yet)
        """
        self.is_verbose = is_verbose
        self.name = name

        # Parents are stored in a dedicated object to keep the relationship explicit.
        # Initially no mother or father is set.
        self.parents = partnership_pair()

        # Children belonging to this partnership. Each child will also get a back-reference
        # pointing to this partnership via child.child_backref when added.
        self.children: List[person] = []

    def __str__(self):
        """
        Returns a readable string representation of the partnership node.

        Shows:
        - mother name (or None)
        - father name (or None)
        - list of children names
        - label (self.name if given, otherwise "partnership")
        """
        mother = self.parents.mother.name if self.parents.mother else None
        father = self.parents.father.name if self.parents.father else None
        child_names = [c.name for c in self.children]
        label = self.name if self.name is not None else "partnership"
        return f"{label}(mother={mother}, father={father}, children={child_names})"

    def __repr__(self):
        """
        Developer-friendly representation; for simplicity reuse __str__.
        """
        return self.__str__()

    def is_parent(self, individual):
        """
        Checks whether the given individual is one of the parents in this partnership.

        Parameters:
        - individual: a person to test

        Returns:
        - True if individual is mother OR father, else False
        """
        return self.is_mother(individual) or self.is_father(individual)

    def is_mother(self, individual):
        """
        Checks whether the given person is the mother of this partnership.

        Returns:
        - True if mother exists and equals the individual
        """
        return self.parents.mother is not None and self.parents.mother == individual

    def is_father(self, individual):
        """
        Checks whether the given person is the father of this partnership.

        Returns:
        - True if father exists and equals the individual
        """
        return self.parents.father is not None and self.parents.father == individual

    def add_parent(self, parent):
        """
        Adds a single parent to this partnership and maintains a *back-reference*
        from the parent -> this partnership.

        This method enforces:
        - Parent cannot be None
        - Parent must be either female_person (mother) or male_person (father)
        - You cannot overwrite an already-set mother/father with a different person

        Side effect:
        - Adds this partnership to parent.partnership_backrefs if not already present.

        Parameters:
        - parent: a female_person or male_person instance

        Raises:
        - ValueError: if parent is None, OR mother/father already set to a different person
        - TypeError: if parent is not male_person or female_person
        """
        if parent is None:
            raise ValueError("Cannot add None as a parent.")

        # If parent is female, she is stored as mother.
        if isinstance(parent, female_person):
            # Prevent accidental overwriting with a different mother.
            if self.parents.mother is not None and self.parents.mother != parent:
                raise ValueError("Mother already set for this partnership.")
            self.parents.mother = parent

        # If parent is male, he is stored as father.
        elif isinstance(parent, male_person):
            # Prevent accidental overwriting with a different father.
            if self.parents.father is not None and self.parents.father != parent:
                raise ValueError("Father already set for this partnership.")
            self.parents.father = parent

        # Any other type is not accepted as a "parent" in this model.
        else:
            raise TypeError("Parent must be a male_person or female_person.")

        # Maintain bidirectional relationship:
        # parent knows which partnerships they are a parent in.
        if self not in parent.partnership_backrefs:
            parent.partnership_backrefs.append(self)

    def add_parents(self, *parents):
        """
        Convenience method: adds multiple parents by calling add_parent repeatedly.

        Example:
            ps.add_parents(mother_obj, father_obj)

        Parameters:
        - *parents: variable number of person objects (must be male/female persons)
        """
        for p in parents:
            self.add_parent(p)

    def add_child(self, child):
        """
        Adds a child to this partnership and sets child's back-reference to this partnership.

        Rules enforced:
        - Child cannot be None
        - A child can belong to only ONE partnership as their parent-couple
          (child.child_backref must be None or already equal to this partnership)
        - Child will not be duplicated in the children list

        Side effect:
        - Sets child.child_backref = self

        Parameters:
        - child: a person instance

        Raises:
        - ValueError: if child is None OR child already belongs to another partnership
        """
        if child is None:
            raise ValueError("Cannot add None as a child.")

        # If child already has parent partnership and it is NOT this one,
        # then it would mean conflicting parent assignments.
        if child.child_backref is not None and child.child_backref is not self:
            raise ValueError(f"Child {child.name} already belongs to another partnership.")

        # Avoid duplicates in children list.
        if child not in self.children:
            self.children.append(child)

        # Maintain child -> parents partnership linkage.
        child.child_backref = self

    def add_children(self, *children):
        """
        Convenience method: adds multiple children by calling add_child repeatedly.

        Example:
            ps.add_children(child1, child2, child3)

        Parameters:
        - *children: variable number of person objects
        """
        for c in children:
            self.add_child(c)

    @staticmethod
    def traverse(
        start_person,
        start_level=0,
        is_verbose=True,
        is_level_sort=False,
        is_level_sort_reverse=True,
    ) -> tuple[List["visit_node"], "visit_node"]:
        """
        Breadth-first traversal over the entire family graph starting from start_person.

        This traversal explores:
        1) Ancestors parents, grandparents,by going up through child_backref
        2) Partners (spouses / co-parents) through partnership_backrefs
        3) Descendants (children, grandchildren, ...) through partnership_backrefs children lists

        Level convention used:
        - level increases when moving UP to ancestors (parent = current_level + 1)
        - level decreases when moving DOWN to descendants (child = current_level - 1)
        - partners stay at the same level (partner = current_level)

        Returns:
        - visited_nodes: list of visit_node objects, one per unique person encountered
        - lowest_node: the visit_node with the smallest level value encountered
          (typically the farthest descendant reached)

        Parameters:
        - start_person: the root person to start traversal from
        - start_level: starting level assigned to start_person (default 0)
        - is_verbose: print each visit if True
        - is_level_sort: if True, sort visited_nodes by level at the end
        - is_level_sort_reverse: sorting direction if is_level_sort is True

        Notes:
        - Uses a queue (deque) for BFS.
        - Uses a visited_people set to avoid infinite loops / repeated visits.
        """
        # If no start person, return empty traversal and a dummy visit_node.
        if start_person is None:
            return [], visit_node(person_ref=None, level=0)

        visited_people: Set[person] = set()      # Tracks which persons we've already processed
        visited_nodes: List[visit_node] = []     # Output list of visit_node records
        q = deque([(start_person, start_level)]) # BFS queue holds (person, level)

        lowest_node: Optional[visit_node] = None # Track smallest level encountered

        while q:
            cur_person, cur_level = q.popleft()

            # Skip already-visited persons (prevents cycles and duplicates)
            if cur_person in visited_people:
                continue

            visited_people.add(cur_person)

            # Store visit metadata (person + level)
            vn = visit_node(person_ref=cur_person, level=cur_level)
            visited_nodes.append(vn)

            # Update the "lowest" node (smallest level number)
            if lowest_node is None or cur_level < lowest_node.level:
                lowest_node = vn

            # Optional debug output
            if is_verbose:
                print(f"--- visit {cur_person} @ level {cur_level}")

            # 1) Ancestors: go upward
            # If cur_person is a child of some partnership, we can access their parents.
            ps_up = cur_person.child_backref
            if ps_up is not None:
                # mother/father are at level + 1
                if ps_up.parents.mother is not None:
                    q.append((ps_up.parents.mother, cur_level + 1))
                if ps_up.parents.father is not None:
                    q.append((ps_up.parents.father, cur_level + 1))


            # 2) Partners + Descendants (downward traversal)

            # For every partnership where cur_person is listed as a parent:
            for ps in cur_person.partnership_backrefs:
                # Partners: enqueue the other parent(s) at the same level.
                if ps.parents.mother is not None:
                    q.append((ps.parents.mother, cur_level))
                if ps.parents.father is not None:
                    q.append((ps.parents.father, cur_level))

                # Children: enqueue each child at level - 1 (descendant direction).
                for ch in ps.children:
                    q.append((ch, cur_level - 1))

        # Optional sorting by level for downstream processing/reporting.
        if is_level_sort:
            visited_nodes.sort(key=lambda x: x.level, reverse=is_level_sort_reverse)

        # If traversal found no nodes (unlikely unless start_person was None),
        # return a dummy fallback visit_node.
        return visited_nodes, lowest_node if lowest_node is not None else visit_node(None, 0)


class person(object):
    """
    Represents an individual in the family tree.

    Design:
    - Gender is inferred from subclass:
        - male_person  -> gender "male"
        - female_person -> gender "female"
    - Parent information is not stored directly as mother/father fields.
      Instead, each child has:
        child_backref -> partnership
      which contains:
        parents.mother and parents.father

    Relationships stored:
    - child_backref: the partnership that produced this person (their parents-couple)
    - partnership_backrefs: partnerships where this person is a parent (their own children)

    Additional properties:
    - properties dict can store arbitrary metadata such as dna_code, IDs, etc.
    """

    def __init__(self, name=None, dna_code=None, is_verbose=False, **properties):
        """
        Initializes a person.

        Parameters:
        - name: display/name identifier (also used for equality + hashing)
        - dna_code: optional DNA identifier (stored in properties unless already provided)
        - is_verbose: enables warning prints in gender() for unknown types
        - **properties: extra metadata stored in self.properties (flexible key/value storage)

        Fields initialized:
        - child_backref: None until this person is added as a child to a partnership
        - partnership_backrefs: empty list until this person is added as a parent to partnerships
        """
        self.name = name

        # The partnership that contains this person's parents (if known).
        self.child_backref: Optional[partnership] = None

        # Partnerships where this person is a parent (and thus has children).
        self.partnership_backrefs: List[partnership] = []

        self.is_verbose = is_verbose

        # Arbitrary metadata about this person.
        self.properties = properties

        # Store dna_code in properties if provided and not already present.
        if dna_code is not None and "dna_code" not in self.properties:
            self.properties["dna_code"] = dna_code

    def __str__(self):
        """Readable string representation for debugging/logging."""
        return f"{self.__class__.__name__}(name={self.name!r})"

    def __repr__(self):
        """Developer-friendly representation; reuse __str__."""
        return self.__str__()

    def __eq__(self, other_person):
        """
        Two person objects are considered equal if:
        - other_person is also a person
        - names are identical

        Note:
        - This means name must be unique in the family tree for correct behavior.
        """
        if other_person is None or not isinstance(other_person, person):
            return False
        return self.name == other_person.name

    def __hash__(self):
        """
        Enables using person objects in sets/dicts.

        Hash is based on name to stay consistent with __eq__.
        """
        return hash(self.name)

    def set_property(self, name, value):
        """
        Sets/updates one property value.

        Parameters:
        - name: property key
        - value: property value
        """
        self.properties[name] = value

    def get_property(self, name, default=None):
        """
        Retrieves a property value by key.

        Parameters:
        - name: property key
        - default: value to return if key not present

        Returns:
        - self.properties[name] if exists, else default
        """
        return self.properties.get(name, default)

    def set_properties(self, **properties):
        """
        Bulk update properties.

        Example:
            p.set_properties(age=20, country="TR")

        Parameters:
        - **properties: key/value pairs to merge into self.properties
        """
        for cur_prop, cur_value in properties.items():
            self.properties[cur_prop] = cur_value

    def gender(self):
        """
        Determines the gender string based on subclass.

        Returns:
        - "male" if instance of male_person
        - "female" if instance of female_person
        - None otherwise (with optional warning if verbose)

        Notes:
        - person class itself has no fixed gender until subclassed.
        """
        if isinstance(self, male_person):
            return "male"
        elif isinstance(self, female_person):
            return "female"
        else:
            if self.is_verbose:
                print(f"### WARNING: Person {self.name} is neither male nor female!")
            return None

    def is_male(self):
        """Convenience boolean check for male gender."""
        return self.gender() == "male"

    def is_female(self):
        """Convenience boolean check for female gender."""
        return self.gender() == "female"

    def is_child(self):
        """
        Returns True if this person has known parents (i.e., child_backref is set).
        """
        return self.child_backref is not None

    def is_parent_of(self, child):
        """
        Checks if this person is a parent of the given child.

        Logic:
        - Look at child's child_backref partnership (their parent partnership)
        - Check if self is mother or father in that partnership

        Parameters:
        - child: a person

        Returns:
        - True if self is listed as a parent of child, else False
        """
        ps = child.child_backref
        return bool(ps and ps.is_parent(self))

    def is_parent(self):
        """
        Checks whether this person is a parent of *anyone* in the tree.

        Logic:
        - If they are a parent in any partnership AND that partnership has children,
          then they are a parent.

        Returns:
        - True if at least one partnership has >= 1 child, else False
        """
        for cur_partnership in self.partnership_backrefs:
            if len(cur_partnership.children):
                return True
        return False

    def descendants(self):
        """
        Returns a list of all descendants of this person (children, grandchildren, ...).

        Important behavior:
        - Traverses downward only (children through partnerships).
        - Does NOT include partners/spouses.
        - Uses BFS with a visited set to avoid duplicates/cycles.

        Returns:
        - List of unique person objects representing descendants.
        """
        out: List[person] = []
        visited: Set[person] = set()
        q = deque()

        # Start with direct children from each partnership where self is a parent.
        for ps in self.partnership_backrefs:
            for ch in ps.children:
                q.append(ch)

        # BFS over descendants: each descendant may have their own children.
        while q:
            cur = q.popleft()
            if cur in visited:
                continue
            visited.add(cur)
            out.append(cur)

            # Add cur's children (if cur is a parent in any partnerships).
            for ps in cur.partnership_backrefs:
                for ch in ps.children:
                    q.append(ch)

        return out

    def ancestors(self):
        """
        Returns a list of all ancestors of this person (parents, grandparents, ...).

        Important behavior:
        - Traverses upward only using child_backref to find parents.
        - Does NOT include partners/spouses.
        - Uses BFS with a visited set to avoid duplicates/cycles.

        Returns:
        - List of unique person objects representing ancestors.
        """
        out: List[person] = []
        visited: Set[person] = set()
        q = deque()

        # Start with direct parents (if known).
        ps = self.child_backref
        if ps is not None:
            if ps.parents.mother is not None:
                q.append(ps.parents.mother)
            if ps.parents.father is not None:
                q.append(ps.parents.father)

        # BFS over ancestors: each ancestor may have their own parents.
        while q:
            cur = q.popleft()
            if cur in visited:
                continue
            visited.add(cur)
            out.append(cur)

            ps2 = cur.child_backref
            if ps2 is not None:
                if ps2.parents.mother is not None:
                    q.append(ps2.parents.mother)
                if ps2.parents.father is not None:
                    q.append(ps2.parents.father)

        return out


class male_person(person):
    """
    Male person type.
    Used to infer gender == "male" via isinstance checks.
    """
    pass


class female_person(person):
    """
    Female person type.
    Used to infer gender == "female" via isinstance checks.
    """
    pass


@dataclass
class partnership_pair:
    """
    Holds the two parents of a partnership.

    Fields:
    - mother: person (typically female_person)
    - father: person (typically male_person)

    Notes:
    - Defaults are None to allow building tree incrementally.
    """
    mother: person = None
    father: person = None


@dataclass(eq=True, frozen=True)
class visit_node:
    """
    Immutable record representing a traversal visit.

    Fields:
    - person_ref: the person visited
    - level: the integer level assigned during traversal

    Why frozen=True:
    - Makes visit_node hashable and safe to store/compare without accidental mutation.
    - Useful when you want to compare nodes or store them in sets/dicts.
    """
    person_ref: person = None
    level: int = None
