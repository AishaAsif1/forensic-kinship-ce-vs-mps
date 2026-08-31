from kinship.family_tree import male_person, female_person, partnership


# FAMILY-3


# Partnerships (top + middle + bottom)
p0 = partnership(name="P0( T19_F2_XYA, T19_F2_XXUB )")              # top couple (both TBR)
p1 = partnership(name="P1( T19_F2_XYU1, T19_F2_XXU2 )")             # left middle couple (both TBR)
p2 = partnership(name="P2( T19_F2_XYU3, T19_F2_XXU4 )")             # right middle couple (XYU3 TBR)

p3 = partnership(name="P3( T19_F2_XY09, T19_F2_XX08 )")
p4 = partnership(name="P4( T19_F2_XY12, T19_F2_XX10 )")
p5 = partnership(name="P5( T19_F2_XYU5, T19_F2_XXU6 )")

p6 = partnership(name="P6( T19_F2_XYU7, T19_F2_XX02 )")

# People (top generation)
f3_xxa  = male_person(name="T19_F2_XYA", is_typed=False, tbr=True)
f3_xxub = female_person(name="T19_F2_XXUB", is_typed=False, tbr=True)

# Their children (two males shown: XYU1 and XYU3)
f3_xyu1 = male_person(name="T19_F2_XYU1", is_typed=False, tbr=True)
f3_xyu3 = male_person(name="T19_F2_XYU3", is_typed=False, tbr=True)

# Spouses of those children
f3_xxu2 = female_person(name="T19_F2_XXU2", is_typed=False, tbr=True)
f3_xxu4 = female_person(name="T19_F2_XXU4")

# Children of (XYU1, XXU2): XY09 and XYU5
f3_xy09 = male_person(name="T19_F2_XY09")
f3_xyu5 = male_person(name="T19_F2_XYU5", is_typed=False)

# Spouses + descendants on left branch
f3_xx08 = female_person(name="T19_F2_XX08")
f3_xy12 = male_person(name="T19_F2_XY12")
f3_xx10 = female_person(name="T19_F2_XX10")

# Children of (XY12, XX10): XY11 and XY13
f3_xy11 = male_person(name="T19_F2_XY11")
f3_xy13 = male_person(name="T19_F2_XY13")

# Spouse + child of (XYU5, XXU6)
f3_xxu6 = female_person(name="T19_F2_XXU6")
f3_xy04 = male_person(name="T19_F2_XY04")

# Right branch children of (XYU3, XXU4): XX02, XYU7, XX06, XX07
f3_xx02 = female_person(name="T19_F2_XX02")
f3_xyu7 = male_person(name="T19_F2_XYU7", is_typed=False)
f3_xx06 = female_person(name="T19_F2_XX06")
f3_xx07 = female_person(name="T19_F2_XX07")

# Child of (XX02, XYU7): XX01
f3_xx01 = female_person(name="T19_F2_XX01")

# Wire parents/children
p0.add_parents(f3_xxa, f3_xxub)
p0.add_children(f3_xyu1, f3_xyu3)

p1.add_parents(f3_xyu1, f3_xxu2)
p1.add_children(f3_xy09, f3_xyu5)

p2.add_parents(f3_xyu3, f3_xxu4)
p2.add_children(f3_xx02, f3_xyu7, f3_xx06, f3_xx07)

p3.add_parents(f3_xy09, f3_xx08)
p3.add_children(f3_xy12)

p4.add_parents(f3_xy12, f3_xx10)
p4.add_children(f3_xy11, f3_xy13)

p5.add_parents(f3_xyu5, f3_xxu6)
p5.add_children(f3_xy04)

p6.add_parents(f3_xyu7, f3_xx02)
p6.add_children(f3_xx01)

# CRITICAL
start_person = f3_xyu3
