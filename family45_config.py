from kinship.family_tree import male_person, female_person, partnership


# FAMILY-45


# Partnerships
p1  = partnership(name="P1( T19_F3_XX20F, T19_F3_XX20M )")
p2  = partnership(name="P2( T19_F3_XX20, T19_F3_XY21 )")
p3  = partnership(name="P3( T19_F3_XX23, T19_F3_XYU1 )")
p4  = partnership(name="P4( T19_F3_XX25, T19_F3_XYU2 )")
p11 = partnership(name="P11( T19_F3_XYU3, T19_F3_XXU4 )")

p5  = partnership(name="P5( T19_F3_XXUB, T19_F3_XYA )")
p6  = partnership(name="P6( T19_F3_XX06, T19_F3_XYU5 )")
p7  = partnership(name="P7( T19_F3_XX09, T19_F3_XY10 )")
p8  = partnership(name="P8( T19_F3_XY07, T19_F3_XXU6 )")
p9  = partnership(name="P9( T19_F3_XY12, T19_F3_XX13 )")
p10 = partnership(name="P10( T19_F3_XXU7, T19_F3_XY17 )")

# People (left-top: TBR couple)
f3_xx20f = male_person(name="T19_F3_XX20F", is_typed=False, tbr=True)
f3_xx20m = female_person(name="T19_F3_XX20M", is_typed=False, tbr=True)

# Their child + spouse
f3_xx20 = female_person(name="T19_F3_XX20")
f3_xy21 = male_person(name="T19_F3_XY21")

# Children of XX20+XY21
f3_xx23 = female_person(name="T19_F3_XX23")
f3_xx25 = female_person(name="T19_F3_XX25")
f3_xyu3 = male_person(name="T19_F3_XYU3", is_typed=False)

# Spouses and children on left branch
f3_xyu1 = male_person(name="T19_F3_XYU1", is_typed=False)
f3_xyu2 = male_person(name="T19_F3_XYU2", is_typed=False)
f3_xy24 = male_person(name="T19_F3_XY24")
f3_xx26 = female_person(name="T19_F3_XX26")

# Right-top: TBR couple
f3_xxub = female_person(name="T19_F3_XXUB", is_typed=False, tbr=True)
f3_xya  = male_person(name="T19_F3_XYA", is_typed=False, tbr=True)

# Their children
f3_xx06 = female_person(name="T19_F3_XX06")
f3_xy12 = male_person(name="T19_F3_XY12")

# Spouses
f3_xyu5 = male_person(name="T19_F3_XYU5", is_typed=False)
f3_xx13 = female_person(name="T19_F3_XX13")

# Children of XX06+XYU5
f3_xxu4 = female_person(name="T19_F3_XXU4", is_typed=False)  # also spouse of XYU3
f3_xx09 = female_person(name="T19_F3_XX09")
f3_xy07 = male_person(name="T19_F3_XY07")

# Spouses + descendants
f3_xy10 = male_person(name="T19_F3_XY10")
f3_xxu6 = female_person(name="T19_F3_XXU6", is_typed=False)
f3_xy11 = male_person(name="T19_F3_XY11")
f3_xy08 = male_person(name="T19_F3_XY08")

# Child of XY12+XX13 and next generation
f3_xxu7 = female_person(name="T19_F3_XXU7", is_typed=False)
f3_xy17 = male_person(name="T19_F3_XY17")
f3_xx19 = female_person(name="T19_F3_XX19")
f3_xxu8 = female_person(name="T19_F3_XXU8", is_typed=False)

# Children of XYU3+XXU4
f3_xx04 = female_person(name="T19_F3_XX04")
f3_xy05 = male_person(name="T19_F3_XY05")

# Wire parents/children (left side)
p1.add_parents(f3_xx20f, f3_xx20m)
p1.add_children(f3_xx20)

p2.add_parents(f3_xy21, f3_xx20)
p2.add_children(f3_xx23, f3_xx25, f3_xyu3)

p3.add_parents(f3_xyu1, f3_xx23)
p3.add_children(f3_xy24)

p4.add_parents(f3_xyu2, f3_xx25)
p4.add_children(f3_xx26)

# Wire parents/children (right side)
p5.add_parents(f3_xya, f3_xxub)
p5.add_children(f3_xx06, f3_xy12)

p6.add_parents(f3_xyu5, f3_xx06)
p6.add_children(f3_xxu4, f3_xx09, f3_xy07)

p7.add_parents(f3_xy10, f3_xx09)
p7.add_children(f3_xy11)

p8.add_parents(f3_xy07, f3_xxu6)
p8.add_children(f3_xy08)

p9.add_parents(f3_xy12, f3_xx13)
p9.add_children(f3_xxu7)

p10.add_parents(f3_xy17, f3_xxu7)
p10.add_children(f3_xx19, f3_xxu8)

# Bridge couple (XYU3 + XXU4) connecting left/right halves
p11.add_parents(f3_xyu3, f3_xxu4)
p11.add_children(f3_xx04, f3_xy05)

# CRITICAL
start_person = f3_xyu3
