from kinship.family_tree import male_person, female_person, partnership


# FAMILY-2 (minimal tree to satisfy tests)


# Partnership 1: XYU1 + XX32 are parents of XX28 and XX30
p1 = partnership(name="Partnership( T19_F1_XYU1, T19_F1_XX32 )")

f2_xyu1 = male_person(name="T19_F1_XYU1", is_typed=False)
f2_xx32 = female_person(name="T19_F1_XX32")

f2_xx28 = female_person(name="T19_F1_XX28")
f2_xx30 = female_person(name="T19_F1_XX30")

p1.add_parents(f2_xyu1, f2_xx32)
p1.add_children(f2_xx28, f2_xx30)

# Partnership 2: XX28 has a child XY26 (making XX32 grandparent of XY26)
p2 = partnership(name="Partnership( T19_F1_XY25, T19_F1_XX28 )")

f2_xy25 = male_person(name="T19_F1_XY25")
f2_xy26 = male_person(name="T19_F1_XY26")

p2.add_parents(f2_xy25, f2_xx28)
p2.add_children(f2_xy26)

# CRITICAL: traversal starts here; must be connected to everyone above
start_person = f2_xyu1
