"""Original syllabus-aligned notes for CBSE and GSEB, Standards 6 to 10.

These notes are written for MathGuide. They are not copies of NCERT or GSEB textbooks.
"""


def _formulas(*pairs: tuple[str, str]) -> list[dict]:
    return [{"name": name, "expr": expr} for name, expr in pairs]


TOPICS: dict[str, dict] = {
    "large_numbers": {
        "summary": "The place of a digit decides its value. Read a number from the left and compare the first place that differs.",
        "aliases": ["place value", "expanded form", "large number", "crore", "lakh"],
        "formulas": _formulas(
            ("Place value", "Value of a digit = digit × value of its place"),
            ("Expanded form", "3456 = 3×1000 + 4×100 + 5×10 + 6"),
        ),
    },
    "whole_numbers": {
        "summary": "Whole numbers are 0, 1, 2, 3, and so on. Zero is the smallest whole number, and there is no largest one.",
        "aliases": ["whole number", "successor", "predecessor", "zero"],
        "formulas": _formulas(
            ("Successor", "Successor of n = n + 1"),
            ("Predecessor", "Predecessor of n = n − 1, for n > 0"),
        ),
    },
    "factors": {
        "summary": "A factor divides a number exactly. A multiple is that number counted again and again. A prime has exactly two factors, 1 and itself.",
        "aliases": ["factor", "multiple", "prime", "composite", "divisibility"],
        "formulas": _formulas(
            ("Divisibility by 2", "Last digit is even"),
            ("Divisibility by 3", "Sum of digits is divisible by 3"),
            ("Divisibility by 5", "Last digit is 0 or 5"),
        ),
    },
    "geometry_ideas": {
        "summary": "A point marks a position. A line goes on in both directions. A ray starts at a point and goes one way. A line segment has two endpoints.",
        "aliases": ["point", "line", "ray", "segment", "curve"],
        "formulas": _formulas(
            ("Line segment", "A segment is named by its two endpoints"),
            ("Ray", "A ray has one endpoint and no second end"),
        ),
    },
    "elementary_shapes": {
        "summary": "An angle is a turn between two rays. A triangle has 3 sides, a quadrilateral has 4. A right angle measures 90 degrees.",
        "aliases": ["triangle", "angle", "polygon", "right angle", "acute", "obtuse"],
        "formulas": _formulas(
            ("Right angle", "90°"),
            ("Straight angle", "180°"),
            ("Full turn", "360°"),
        ),
    },
    "integers": {
        "summary": "Integers include positive whole numbers, negative whole numbers, and zero. Adding a negative moves left on the number line.",
        "aliases": ["integer", "negative", "number line", "additive inverse"],
        "rich": True,
        "formulas": _formulas(
            ("Additive inverse", "a + (−a) = 0"),
            ("Subtracting", "a − b = a + (−b)"),
            ("Same signs", "(−a)(−b) = ab"),
            ("Different signs", "(−a)(b) = −ab"),
        ),
    },
    "fractions": {
        "summary": "A fraction is a part of a whole. Add fractions with the same denominator by adding the numerators and keeping the denominator.",
        "aliases": ["fraction", "numerator", "denominator", "equivalent"],
        "formulas": _formulas(
            ("Same denominator", "a/d + b/d = (a + b)/d"),
            ("Equivalent fraction", "a/b = (a×k)/(b×k)"),
            ("Unit fraction", "1/n is one of n equal parts"),
        ),
    },
    "decimals": {
        "summary": "A decimal is a fraction whose denominator is a power of 10. The first digit after the point is tenths, the next is hundredths.",
        "aliases": ["decimal", "tenths", "hundredths"],
        "formulas": _formulas(
            ("Tenths", "0.1 = 1/10"),
            ("Hundredths", "0.01 = 1/100"),
            ("Shift the point", "Multiply by 10: move the decimal point one place right"),
        ),
    },
    "data": {
        "summary": "Data is a collection of numbers or facts. The mean is the equal share, the median is the middle value, and the mode is the most common value.",
        "aliases": ["mean", "average", "median", "mode", "bar graph", "data"],
        "formulas": _formulas(
            ("Mean", "Mean = sum of observations / number of observations"),
            ("Range", "Range = largest − smallest"),
        ),
    },
    "mensuration": {
        "summary": "Perimeter is the distance around a shape. Area is the amount of surface inside it.",
        "aliases": ["perimeter", "area", "rectangle", "square", "mensuration"],
        "formulas": _formulas(
            ("Rectangle perimeter", "P = 2(l + b)"),
            ("Rectangle area", "A = l × b"),
            ("Square perimeter", "P = 4a"),
            ("Square area", "A = a²"),
        ),
    },
    "algebra_intro": {
        "summary": "A letter can stand for an unknown number. An expression combines numbers and letters with operations.",
        "aliases": ["algebra", "variable", "expression", "unknown"],
        "formulas": _formulas(
            ("Simple statement", "If x + a = b, then x = b − a"),
            ("Like a balance", "Do the same operation to both sides"),
        ),
    },
    "ratio": {
        "summary": "A ratio compares two quantities of the same kind. A proportion says two ratios are equal.",
        "aliases": ["ratio", "proportion", "share"],
        "formulas": _formulas(
            ("Ratio", "a : b = a/b"),
            ("Share", "First share of total T in a : b is T × a / (a + b)"),
        ),
    },
    "symmetry": {
        "summary": "A figure has line symmetry if a fold along a line makes the two halves match. Rotational symmetry looks the same after a turn.",
        "aliases": ["symmetry", "mirror", "reflection", "rotation"],
        "formulas": _formulas(
            ("Line symmetry", "The fold line is the axis of symmetry"),
            ("Order of rotation", "Order = number of matching turns in a full 360°"),
        ),
    },
    "constructions": {
        "summary": "A construction uses an unmarked straightedge and a compass. Copy a segment, bisect an angle, or draw a perpendicular from a point.",
        "aliases": ["construction", "compass", "bisector", "perpendicular"],
        "formulas": _formulas(
            ("Perpendicular", "A perpendicular meets a line at 90°"),
            ("Bisector", "An angle bisector cuts the angle into two equal angles"),
        ),
    },
    "simple_equations": {
        "summary": "A simple equation says two expressions are equal. Keep the balance by doing the same step to both sides until the letter is alone.",
        "aliases": ["equation", "solve", "balance", "simple equation"],
        "rich": True,
        "formulas": _formulas(
            ("One-step", "If x + a = b, then x = b − a"),
            ("With a coefficient", "If ax + b = c, then x = (c − b) / a"),
            ("Check", "Put the value back. Both sides must match."),
        ),
    },
    "lines_angles": {
        "summary": "Complementary angles add to 90°. Supplementary angles add to 180°. Vertically opposite angles formed by two crossing lines are equal.",
        "aliases": ["complementary", "supplementary", "vertically opposite", "transversal", "parallel"],
        "rich": True,
        "formulas": _formulas(
            ("Complement", "Complement of x° = 90° − x°"),
            ("Supplement", "Supplement of x° = 180° − x°"),
            ("Linear pair", "Adjacent angles on a straight line add to 180°"),
            ("Vertically opposite", "Vertically opposite angles are equal"),
        ),
    },
    "triangles": {
        "summary": "The three interior angles of a triangle add to 180°. In a right triangle, the square of the hypotenuse equals the sum of the squares of the other two sides.",
        "aliases": ["triangle", "hypotenuse", "pythagoras", "angle sum", "right triangle"],
        "rich": True,
        "formulas": _formulas(
            ("Angle sum", "∠A + ∠B + ∠C = 180°"),
            ("Exterior angle", "Exterior angle = sum of the two remote interior angles"),
            ("Pythagoras", "a² + b² = c², where c is the hypotenuse"),
        ),
    },
    "congruence": {
        "summary": "Two triangles are congruent when one can be placed exactly on the other. SSS, SAS, ASA, and RHS are the tests used in class.",
        "aliases": ["congruent", "congruence", "SSS", "SAS", "ASA", "RHS"],
        "formulas": _formulas(
            ("SSS", "Three sides equal three sides"),
            ("SAS", "Two sides and the included angle"),
            ("ASA", "Two angles and the included side"),
            ("RHS", "Right angle, hypotenuse, and one side"),
        ),
    },
    "percentage": {
        "summary": "A percentage is a fraction with denominator 100. To find p percent of a number, multiply by p and divide by 100.",
        "aliases": ["percent", "percentage", "profit", "loss", "discount"],
        "formulas": _formulas(
            ("Percent of a number", "p% of N = (p / 100) × N"),
            ("As a fraction", "p% = p/100"),
            ("Increase", "New amount = original × (100 + r) / 100"),
        ),
    },
    "rationals": {
        "summary": "A rational number is a fraction of two integers with a non-zero denominator. The same rules of signs used for integers still apply.",
        "aliases": ["rational", "rational number"],
        "formulas": _formulas(
            ("Standard form", "Denominator positive, fraction in lowest terms"),
            ("Addition", "a/b + c/b = (a + c)/b"),
            ("Multiplication", "(a/b) × (c/d) = (ac)/(bd)"),
        ),
    },
    "exponents": {
        "summary": "An exponent counts how many times a base is multiplied by itself. Powers of the same base multiply by adding exponents.",
        "aliases": ["exponent", "power", "square", "cube"],
        "formulas": _formulas(
            ("Product", "aᵐ × aⁿ = aᵐ⁺ⁿ"),
            ("Quotient", "aᵐ / aⁿ = aᵐ⁻ⁿ"),
            ("Power of a power", "(aᵐ)ⁿ = aᵐⁿ"),
            ("Zero power", "a⁰ = 1, for a ≠ 0"),
        ),
    },
    "solids": {
        "summary": "A solid has length, width, and height. Faces, edges, and vertices describe a polyhedron. A cube has 6 square faces.",
        "aliases": ["cube", "cuboid", "vertex", "edge", "face", "solid"],
        "formulas": _formulas(
            ("Cube", "6 faces, 12 edges, 8 vertices"),
            ("Euler's check for many polyhedra", "F + V − E = 2"),
        ),
    },
    "linear_one": {
        "summary": "A linear equation in one variable has the variable to the first power only. Collect the variable on one side and the numbers on the other.",
        "aliases": ["linear equation", "both sides", "transpose", "one variable"],
        "rich": True,
        "formulas": _formulas(
            ("Standard move", "ax + b = cx + d gives x = (d − b) / (a − c), if a ≠ c"),
            ("Simple form", "ax + b = c gives x = (c − b) / a"),
            ("Check", "Substitute x into the original equation"),
        ),
    },
    "quadrilaterals": {
        "summary": "A quadrilateral has four sides. Its interior angles add to 360°. A parallelogram has both pairs of opposite sides parallel.",
        "aliases": ["quadrilateral", "parallelogram", "rectangle", "rhombus", "trapezium"],
        "formulas": _formulas(
            ("Angle sum", "∠A + ∠B + ∠C + ∠D = 360°"),
            ("Parallelogram", "Opposite sides are equal and opposite angles are equal"),
        ),
    },
    "squares": {
        "summary": "The square of a number is that number multiplied by itself. A square root is the number which was squared.",
        "aliases": ["square", "square root", "perfect square"],
        "formulas": _formulas(
            ("Square", "n² = n × n"),
            ("Square root", "If n² = N, then √N = n, taking the non-negative root"),
            ("Between squares", "(n + 1)² = n² + 2n + 1"),
        ),
    },
    "cubes": {
        "summary": "The cube of a number is that number multiplied by itself three times. A cube root undoes a cube.",
        "aliases": ["cube", "cube root"],
        "formulas": _formulas(
            ("Cube", "n³ = n × n × n"),
            ("Cube root", "If n³ = N, then ∛N = n"),
        ),
    },
    "algebraic_expressions": {
        "summary": "Like terms have the same letter part and can be added. The square of a sum is the square of each term plus twice their product.",
        "aliases": ["identity", "like terms", "expand", "algebraic expression"],
        "rich": True,
        "formulas": _formulas(
            ("Square of a sum", "(a + b)² = a² + 2ab + b²"),
            ("Square of a difference", "(a − b)² = a² − 2ab + b²"),
            ("Difference of squares", "a² − b² = (a − b)(a + b)"),
            ("Product", "(x + a)(x + b) = x² + (a + b)x + ab"),
        ),
    },
    "proportion": {
        "summary": "Two quantities are in direct proportion when one doubles as the other doubles. They are in inverse proportion when one doubles as the other halves.",
        "aliases": ["direct proportion", "inverse proportion", "unitary"],
        "formulas": _formulas(
            ("Direct", "a/b = c/d"),
            ("Fourth proportional", "If a : b = c : x, then x = bc / a"),
            ("Inverse", "x₁y₁ = x₂y₂"),
        ),
    },
    "factorisation": {
        "summary": "Factorisation writes an expression as a product. Take out a common factor, or use an identity such as a difference of squares.",
        "aliases": ["factorise", "factorize", "common factor"],
        "formulas": _formulas(
            ("Common factor", "ab + ac = a(b + c)"),
            ("Difference of squares", "a² − b² = (a − b)(a + b)"),
            ("Trinomial", "x² + (a + b)x + ab = (x + a)(x + b)"),
        ),
    },
    "graphs": {
        "summary": "The coordinate plane has a horizontal x-axis and a vertical y-axis. A point is written (x, y). The axes divide the plane into four quadrants.",
        "aliases": ["graph", "quadrant", "coordinate", "x-axis", "y-axis", "plot"],
        "formulas": _formulas(
            ("Point", "(x, y)"),
            ("Quadrant I", "x > 0, y > 0"),
            ("Quadrant II", "x < 0, y > 0"),
            ("Quadrant III", "x < 0, y < 0"),
            ("Quadrant IV", "x > 0, y < 0"),
        ),
    },
    "real_numbers": {
        "summary": "Real numbers include rationals and irrationals. Every real number has a decimal expansion. Irrational decimals neither end nor repeat.",
        "aliases": ["real number", "irrational", "rational", "decimal expansion"],
        "formulas": _formulas(
            ("Rational", "p/q with q ≠ 0, p and q integers"),
            ("Between two reals", "Between any two reals there is another real"),
        ),
    },
    "polynomials": {
        "summary": "A polynomial is a sum of terms aₙxⁿ + … + a₁x + a₀. The degree is the highest power with a non-zero coefficient. A zero of p is a number r with p(r) = 0.",
        "aliases": [
            "polynomial",
            "degree",
            "coefficient",
            "zero of a polynomial",
            "binomial",
            "monomial",
            "remainder",
            "factor theorem",
        ],
        "rich": True,
        "formulas": _formulas(
            ("Value", "p(k) means substitute x = k"),
            ("Linear", "Degree 1, for example ax + b"),
            ("Quadratic polynomial", "Degree 2, for example ax² + bx + c"),
            ("Zero", "If p(r) = 0, then r is a zero of p"),
        ),
    },
    "coordinate": {
        "summary": "Distance on the coordinate plane uses the Pythagorean idea on the horizontal and vertical gaps. The midpoint averages the coordinates.",
        "aliases": ["distance formula", "midpoint", "section formula", "coordinate geometry"],
        "formulas": _formulas(
            ("Distance", "√[(x₂ − x₁)² + (y₂ − y₁)²]"),
            ("Midpoint", "((x₁ + x₂)/2, (y₁ + y₂)/2)"),
        ),
    },
    "linear_two": {
        "summary": "A linear equation in two variables has many solutions, one pair (x, y) for each point on its line. Two such equations together can fix a single common point.",
        "aliases": ["two variables", "linear equation", "solution pair"],
        "formulas": _formulas(
            ("One equation", "ax + by + c = 0"),
            ("A solution", "A pair (x, y) that makes the equation true"),
            ("Elimination idea", "Add or subtract to remove one variable"),
        ),
    },
    "euclid": {
        "summary": "Euclid's geometry starts from point, line, and plane, then builds theorems from a short list of axioms and postulates.",
        "aliases": ["euclid", "postulate", "axiom", "theorem"],
        "formulas": _formulas(
            ("Straight line", "A unique line passes through two distinct points"),
            ("Circle postulate", "A circle is fixed by its centre and radius"),
        ),
    },
    "circles": {
        "summary": "Every point on a circle is the same distance from the centre. That distance is the radius. The circumference is the distance around, and the area is the region inside.",
        "aliases": ["circle", "radius", "diameter", "chord", "circumference", "area of a circle"],
        "rich": True,
        "formulas": _formulas(
            ("Diameter", "d = 2r"),
            ("Circumference", "C = 2πr"),
            ("Area", "A = πr²"),
            ("π as 22/7", "A useful class value when the radius is a multiple of 7"),
        ),
    },
    "heron": {
        "summary": "Heron's formula finds the area of a triangle from its three sides. First find the semi-perimeter, then multiply and take the square root.",
        "aliases": ["heron", "semi-perimeter"],
        "formulas": _formulas(
            ("Semi-perimeter", "s = (a + b + c) / 2"),
            ("Area", "√[s(s − a)(s − b)(s − c)]"),
        ),
    },
    "surface_area": {
        "summary": "Surface area is the total area of the faces. Volume is the space inside. A cuboid, a cylinder, a cone, and a sphere each have their own formulas.",
        "aliases": ["surface area", "volume", "cylinder", "cone", "sphere", "cuboid"],
        "formulas": _formulas(
            ("Cuboid volume", "V = l × b × h"),
            ("Cuboid surface", "S = 2(lb + bh + hl)"),
            ("Cylinder volume", "V = πr²h"),
            ("Sphere volume", "V = (4/3)πr³"),
        ),
    },
    "statistics": {
        "summary": "Statistics organises a large list of numbers. Group them, then find the mean, median, or mode of the grouped data.",
        "aliases": ["statistics", "mean", "median", "mode", "frequency"],
        "formulas": _formulas(
            ("Mean of a list", "x̄ = sum of values / count"),
            ("Grouped mean", "x̄ = Σ(fᵢxᵢ) / Σfᵢ"),
        ),
    },
    "probability": {
        "summary": "Probability measures how likely an outcome is. For equally likely outcomes it is the number of favourable outcomes divided by the total number of outcomes.",
        "aliases": ["probability", "outcome", "event", "favourable"],
        "formulas": _formulas(
            ("Equally likely", "P(E) = favourable outcomes / total outcomes"),
            ("Range", "0 ≤ P(E) ≤ 1"),
            ("Sure and impossible", "P(sure) = 1 and P(impossible) = 0"),
        ),
    },
    "linear_pair": {
        "summary": "A pair of linear equations in two variables can be solved by elimination or substitution. The solution is the point that lies on both lines.",
        "aliases": ["pair of linear equations", "elimination", "substitution", "two variables"],
        "rich": True,
        "formulas": _formulas(
            ("General pair", "a₁x + b₁y = c₁ and a₂x + b₂y = c₂"),
            ("Add and subtract", "If x + y = s and x − y = d, then x = (s + d)/2 and y = (s − d)/2"),
            ("Check", "Each original equation must hold for the pair (x, y)"),
        ),
    },
    "quadratic": {
        "summary": "A quadratic equation has the form ax² + bx + c = 0 with a ≠ 0. The discriminant b² − 4ac tells how many real roots there are.",
        "aliases": ["quadratic", "quadratic equation", "discriminant", "roots"],
        "rich": True,
        "formulas": _formulas(
            ("Standard form", "ax² + bx + c = 0"),
            ("Discriminant", "D = b² − 4ac"),
            ("Quadratic formula", "x = (−b ± √D) / (2a)"),
            ("Sum of roots", "For ax² + bx + c = 0, sum = −b/a"),
            ("Product of roots", "For ax² + bx + c = 0, product = c/a"),
        ),
    },
    "ap": {
        "summary": "An arithmetic progression adds the same common difference each time. The nth term is the first term plus (n − 1) differences.",
        "aliases": ["arithmetic progression", "common difference", "nth term"],
        "formulas": _formulas(
            ("nth term", "aₙ = a + (n − 1)d"),
            ("Sum of n terms", "Sₙ = n/2 × [2a + (n − 1)d]"),
            ("Common difference", "d = aₙ − aₙ₋₁"),
        ),
    },
    "trigonometry": {
        "summary": "In a right triangle, sine is opposite over hypotenuse, cosine is adjacent over hypotenuse, and tangent is opposite over adjacent.",
        "aliases": ["trigonometry", "sine", "cosine", "tangent", "sin", "cos", "tan"],
        "rich": True,
        "formulas": _formulas(
            ("Sine", "sin θ = opposite / hypotenuse"),
            ("Cosine", "cos θ = adjacent / hypotenuse"),
            ("Tangent", "tan θ = opposite / adjacent"),
            ("sin 30°", "1/2"),
            ("sin 45°", "1/√2 = √2/2"),
            ("sin 60°", "√3/2"),
            ("cos 30°", "√3/2"),
            ("cos 60°", "1/2"),
            ("tan 45°", "1"),
        ),
    },
    "trig_apps": {
        "summary": "Heights and distances use a right triangle. The line of sight makes an angle of elevation or depression with the horizontal.",
        "aliases": ["angle of elevation", "angle of depression", "height", "distance"],
        "formulas": _formulas(
            ("Elevation", "tan(elevation) = height / horizontal distance"),
            ("Depression", "The angle of depression equals the angle of elevation to the same line"),
        ),
    },
    "circle_areas": {
        "summary": "A sector is a pie-slice of a circle. Its arc and area are the same fraction of the full circle as its angle is of 360°.",
        "aliases": ["sector", "segment", "arc"],
        "formulas": _formulas(
            ("Arc length", "θ/360 × 2πr"),
            ("Sector area", "θ/360 × πr²"),
        ),
    },
}


RICH_BODY = {
    "integers": """
## The number line

Integers are …, −3, −2, −1, 0, 1, 2, 3, … Positive integers stand to the right of zero. Negative integers stand to the left. The additive inverse of a number is the same distance from zero on the other side, and a + (−a) = 0.

## Addition and subtraction

Adding a positive integer moves right. Adding a negative integer moves left.

- 4 + (−7) = −3
- (−6) + (−2) = −8
- (−8) + 5 = −3

Subtracting a number is the same as adding its inverse: a − b = a + (−b). So 7 − (−4) = 7 + 4 = 11.

## Multiplication

The product of two integers with the same sign is positive. The product of two integers with different signs is negative.

- (−4) × (−3) = 12
- (−4) × 3 = −12

## Worked example

Compute (−12) + 5 − (−3).

Step 1. (−12) + 5 = −7.
Step 2. Subtracting −3 means adding 3.
Step 3. −7 + 3 = −4.

Answer: −4.

## A similar problem

Keep the pattern and change the numbers. Compute (−9) + 4 − (−6). The same moves give −9 + 4 + 6 = 1.
""",
    "simple_equations": """
## Keeping a balance

An equation says the left side equals the right side. Whatever you add, subtract, multiply, or divide, do it to both sides. The letter then stands alone, and that number is the solution.

For ax + b = c, with a not zero:

Step 1. Subtract b from both sides: ax = c − b.
Step 2. Divide both sides by a: x = (c − b) / a.
Step 3. Check by putting x back into the original equation.

## Worked example

Solve 3x + 4 = 19.

Step 1. Subtract 4 from both sides: 3x = 15.
Step 2. Divide by 3: x = 5.
Step 3. Check: 3(5) + 4 = 15 + 4 = 19.

Answer: x = 5.

## A similar problem

Solve 2x + 3 = 11. Subtract 3, then divide by 2. You should get x = 4, and 2(4) + 3 = 11.
""",
    "linear_one": """
## Variable on both sides

A linear equation in one variable may start with the letter on both sides, for example 5x + 2 = 2x + 14. Move letter terms to one side and number terms to the other.

Step 1. Subtract 2x from both sides: 3x + 2 = 14.
Step 2. Subtract 2: 3x = 12.
Step 3. Divide by 3: x = 4.
Step 4. Check in the original equation: 5(4) + 2 = 22 and 2(4) + 14 = 22.

If the equation is already ax + b = c, then x = (c − b) / a.

## Worked example

Solve 2x + 3 = x + 8.

Step 1. Subtract x from both sides: x + 3 = 8.
Step 2. Subtract 3: x = 5.
Check: 2(5) + 3 = 13 and 5 + 8 = 13.

Answer: x = 5.

## A similar problem

Solve 4x − 7 = 2x + 5. Bring the x terms together and the numbers together. The solution is x = 6.
""",
    "algebraic_expressions": """
## Terms and identities

A term is a number, a letter, or a product of those. Like terms have the same letter part, so 3x and 5x combine to 8x, but 3x and 5x² do not.

These identities are used again and again:

- (a + b)² = a² + 2ab + b²
- (a − b)² = a² − 2ab + b²
- a² − b² = (a − b)(a + b)
- (x + a)(x + b) = x² + (a + b)x + ab

## Worked example

Expand (x + 3)(x + 5).

The coefficient of x is 3 + 5 = 8, and the constant term is 3 × 5 = 15.

Answer: x² + 8x + 15.

## A similar problem

Expand (x + 2)(x + 6). The middle coefficient is 2 + 6 = 8, and the last term is 12, so the product is x² + 8x + 12.
""",
    "polynomials": """
## Degree, value, and zeros

A polynomial in x is a sum of powers of x with number coefficients. The degree is the highest power that still has a non-zero coefficient. A quadratic polynomial has degree 2. That is not the same as solving a quadratic equation, which comes later.

The value p(k) is what you get by replacing x with k. A zero of p is a number r such that p(r) = 0.

## Worked example

Let p(x) = x² − 5x + 6. Find p(2).

p(2) = 2² − 5(2) + 6 = 4 − 10 + 6 = 0.

So 2 is a zero of this polynomial. The other zero is 3, because p(3) = 9 − 15 + 6 = 0.

## A similar problem

Let q(x) = x² + 2x − 3. Find q(1). q(1) = 1 + 2 − 3 = 0, so 1 is a zero.
""",
    "lines_angles": """
## Pairs of angles

Two angles are complementary when they add to 90°. They are supplementary when they add to 180°. A linear pair is two adjacent angles that form a straight line, so they are supplementary.

When two lines cross, the vertically opposite angles are equal.

If a transversal cuts two parallel lines, corresponding angles are equal, alternate interior angles are equal, and co-interior angles add to 180°.

## Worked example

The complement of 37° is 90° − 37° = 53°.
The supplement of 110° is 180° − 110° = 70°.

## A similar problem

Find the complement of 28° and the supplement of 65°. The complement is 62°. The supplement is 115°.
""",
    "triangles": """
## Angle sum and the right triangle

Draw any triangle and tear off the three corners. They fit together as a straight line. That is why the interior angles add to 180°.

If two angles are known, the third is 180° minus their sum.

In a right triangle the side opposite the right angle is the hypotenuse, the longest side. Pythagoras' theorem says a² + b² = c².

## Worked example

Two angles of a triangle are 40° and 75°. The third angle is 180° − 40° − 75° = 65°.

A right triangle has legs 3 cm and 4 cm. The hypotenuse is √(3² + 4²) = √(9 + 16) = √25 = 5 cm.

## A similar problem

Two angles are 55° and 60°. The third angle is 65°. Legs of 6 cm and 8 cm give a hypotenuse of 10 cm.
""",
    "circles": """
## Radius, circumference, and area

The centre is the middle point. The radius is the distance from the centre to any point on the circle. The diameter passes through the centre and is twice the radius. A chord joins two points on the circle. The diameter is the longest chord.

The circumference is the distance around the circle: C = 2πr.
The area is the region inside: A = πr².

In class calculations, π is often taken as 22/7 when the radius is a multiple of 7.

## Worked example

A circle has radius 7 cm. Take π = 22/7.

Circumference = 2 × (22/7) × 7 = 44 cm.
Area = (22/7) × 7 × 7 = 154 cm².

## A similar problem

Radius 14 cm and π = 22/7. The circumference is 88 cm and the area is 616 cm².
""",
    "linear_pair": """
## Two equations, two unknowns

A single linear equation in x and y has many solutions. A second equation can pin down one common pair, if the lines meet.

Elimination removes one letter. If the coefficients of that letter match, subtract. If they are opposites, add.

A handy special case:

- x + y = s
- x − y = d

Adding gives 2x = s + d, so x = (s + d) / 2.
Subtracting gives 2y = s − d, so y = (s − d) / 2.

## Worked example

Solve x + y = 10 and x − y = 4.

Step 1. Add: 2x = 14, so x = 7.
Step 2. Then y = 10 − 7 = 3.
Check: 7 + 3 = 10 and 7 − 3 = 4.

Answer: x = 7, y = 3.

## A similar problem

Solve x + y = 12 and x − y = 2. Then x = 7 and y = 5.
""",
    "quadratic": """
## Standard form and the discriminant

Write the equation as ax² + bx + c = 0 with a ≠ 0. The discriminant is D = b² − 4ac.

- If D > 0 there are two different real roots.
- If D = 0 there is one repeated real root.
- If D < 0 there is no real root.

The quadratic formula is x = (−b ± √D) / (2a).

For a = 1, if the roots are p and q, the equation is x² − (p + q)x + pq = 0. The sum of the roots is −b/a and the product is c/a.

## Worked example

Solve x² − 5x + 6 = 0.

Here a = 1, b = −5, c = 6.
D = (−5)² − 4(1)(6) = 25 − 24 = 1.
x = (5 ± 1) / 2.
So x = 3 or x = 2.

Sum of roots = 5 = −b. Product of roots = 6 = c.

## A similar problem

Solve x² − 7x + 12 = 0. The roots are 3 and 4. Their sum is 7 and their product is 12.
""",
    "trigonometry": """
## Ratios in a right triangle

Place the angle θ at one acute corner of a right triangle.

- sin θ = opposite / hypotenuse
- cos θ = adjacent / hypotenuse
- tan θ = opposite / adjacent

The hypotenuse is never the opposite or the adjacent side. It is the side across from the right angle.

Standard values to remember:

- sin 0° = 0, sin 30° = 1/2, sin 45° = √2/2, sin 60° = √3/2, sin 90° = 1
- cos 0° = 1, cos 30° = √3/2, cos 45° = √2/2, cos 60° = 1/2, cos 90° = 0
- tan 45° = 1, and tan 30° = 1/√3, tan 60° = √3

## Worked example

A right triangle has opposite side 3 cm and hypotenuse 6 cm for the angle θ.

sin θ = 3/6 = 1/2, so θ = 30°.

If the opposite side is 5 cm and the adjacent side is 5 cm, tan θ = 5/5 = 1, so θ = 45°.

## A similar problem

Opposite side 4 cm, hypotenuse 8 cm. Then sin θ = 4/8 = 1/2, so the angle is 30°.
""",
}


CBSE: dict[int, list[tuple[str, str]]] = {
    6: [
        ("Patterns in Mathematics", "algebra_intro"),
        ("Lines and Angles", "lines_angles"),
        ("Number Play", "factors"),
        ("Data Handling and Presentation", "data"),
        ("Prime Time", "factors"),
        ("Perimeter and Area", "mensuration"),
        ("Fractions", "fractions"),
        ("Playing with Constructions", "constructions"),
        ("Symmetry", "symmetry"),
        ("The Other Side of Zero", "integers"),
    ],
    7: [
        ("Large Numbers Around Us", "large_numbers"),
        ("Arithmetic Expressions", "algebra_intro"),
        ("A Peek Beyond the Point", "decimals"),
        ("Expressions using Letter-Numbers", "algebra_intro"),
        ("Parallel and Intersecting Lines", "lines_angles"),
        ("Number Play", "factors"),
        ("A Tale of Three Intersecting Lines", "triangles"),
        ("Working with Fractions", "fractions"),
        ("Geometric Twins", "congruence"),
        ("Operations with Integers", "integers"),
        ("Finding Common Ground", "factors"),
        ("Another Peek Beyond the Point", "decimals"),
        ("Connecting the Dots", "data"),
        ("Constructions and Tilings", "constructions"),
        ("Finding the Unknown", "simple_equations"),
    ],
    8: [
        ("Rational Numbers", "rationals"),
        ("Linear Equations in One Variable", "linear_one"),
        ("Understanding Quadrilaterals", "quadrilaterals"),
        ("Practical Geometry", "constructions"),
        ("Data Handling", "data"),
        ("Squares and Square Roots", "squares"),
        ("Cubes and Cube Roots", "cubes"),
        ("Comparing Quantities", "percentage"),
        ("Algebraic Expressions and Identities", "algebraic_expressions"),
        ("Visualising Solid Shapes", "solids"),
        ("Mensuration", "mensuration"),
        ("Exponents and Powers", "exponents"),
        ("Direct and Inverse Proportions", "proportion"),
        ("Factorisation", "factorisation"),
        ("Introduction to Graphs", "graphs"),
        ("Playing with Numbers", "factors"),
    ],
    9: [
        ("Number Systems", "real_numbers"),
        ("Polynomials", "polynomials"),
        ("Coordinate Geometry", "coordinate"),
        ("Linear Equations in Two Variables", "linear_two"),
        ("Introduction to Euclid's Geometry", "euclid"),
        ("Lines and Angles", "lines_angles"),
        ("Triangles", "triangles"),
        ("Quadrilaterals", "quadrilaterals"),
        ("Circles", "circles"),
        ("Heron's Formula", "heron"),
        ("Surface Areas and Volumes", "surface_area"),
        ("Statistics", "statistics"),
        ("Probability", "probability"),
    ],
    10: [
        ("Real Numbers", "real_numbers"),
        ("Polynomials", "polynomials"),
        ("Pair of Linear Equations in Two Variables", "linear_pair"),
        ("Quadratic Equations", "quadratic"),
        ("Arithmetic Progressions", "ap"),
        ("Triangles", "triangles"),
        ("Coordinate Geometry", "coordinate"),
        ("Introduction to Trigonometry", "trigonometry"),
        ("Some Applications of Trigonometry", "trig_apps"),
        ("Circles", "circles"),
        ("Areas Related to Circles", "circle_areas"),
        ("Surface Areas and Volumes", "surface_area"),
        ("Statistics", "statistics"),
        ("Probability", "probability"),
    ],
}


GSEB: dict[int, list[tuple[str, str]]] = {
    6: [
        ("Patterns in Mathematics", "algebra_intro"),
        ("Lines and Angles", "lines_angles"),
        ("Number Play", "factors"),
        ("Data Handling and Presentation", "data"),
        ("Prime Time", "factors"),
        ("Perimeter and Area", "mensuration"),
        ("Fractions", "fractions"),
        ("Playing with Constructions", "constructions"),
        ("Symmetry", "symmetry"),
        ("The Other Side of Zero", "integers"),
    ],
    7: [
        ("Large Numbers Around Us", "large_numbers"),
        ("Arithmetic Expressions", "algebra_intro"),
        ("A Peek Beyond the Point", "decimals"),
        ("Expressions using Letter-Numbers", "algebra_intro"),
        ("Parallel and Intersecting Lines", "lines_angles"),
        ("Number Play", "factors"),
        ("A Tale of Three Intersecting Lines", "triangles"),
        ("Working with Fractions", "fractions"),
        ("Geometric Twins", "congruence"),
        ("Operations with Integers", "integers"),
        ("Finding Common Ground", "factors"),
        ("Another Peek Beyond the Point", "decimals"),
        ("Connecting the Dots", "data"),
        ("Constructions and Tilings", "constructions"),
        ("Finding the Unknown", "simple_equations"),
    ],
    8: [
        ("Rational Numbers", "rationals"),
        ("Linear Equations in One Variable", "linear_one"),
        ("Quadrilaterals", "quadrilaterals"),
        ("Constructions", "constructions"),
        ("Data Handling", "data"),
        ("Squares and Square Roots", "squares"),
        ("Cubes and Cube Roots", "cubes"),
        ("Comparing Quantities", "percentage"),
        ("Algebraic Expressions and Identities", "algebraic_expressions"),
        ("Mensuration", "mensuration"),
        ("Exponents and Powers", "exponents"),
        ("Direct and Inverse Proportion", "proportion"),
        ("Factorisation", "factorisation"),
        ("Graphs", "graphs"),
    ],
    9: [
        ("Number Systems", "real_numbers"),
        ("Polynomials", "polynomials"),
        ("Coordinate Geometry", "coordinate"),
        ("Linear Equations in Two Variables", "linear_two"),
        ("Lines and Angles", "lines_angles"),
        ("Triangles", "triangles"),
        ("Quadrilaterals", "quadrilaterals"),
        ("Circles", "circles"),
        ("Heron's Formula", "heron"),
        ("Surface Area and Volume", "surface_area"),
        ("Statistics", "statistics"),
        ("Probability", "probability"),
    ],
    10: [
        ("Real Numbers", "real_numbers"),
        ("Polynomials", "polynomials"),
        ("Pair of Linear Equations", "linear_pair"),
        ("Quadratic Equations", "quadratic"),
        ("Arithmetic Progression", "ap"),
        ("Triangles", "triangles"),
        ("Coordinate Geometry", "coordinate"),
        ("Introduction to Trigonometry", "trigonometry"),
        ("Heights and Distances", "trig_apps"),
        ("Circles", "circles"),
        ("Areas Related to Circles", "circle_areas"),
        ("Surface Area and Volume", "surface_area"),
        ("Statistics", "statistics"),
        ("Probability", "probability"),
    ],
}


def short_body(board: str, standard: int, title: str, summary: str, formulas: list[dict]) -> str:
    lines = "\n".join(f"- **{item['name']}:** {item['expr']}" for item in formulas)
    return (
        f"# {title}\n\n"
        f"Original notes for {board} Standard {standard}. Written for MathGuide, not copied from a textbook.\n\n"
        f"## Idea\n\n{summary}\n\n"
        "## How to study this chapter\n\n"
        "1. Copy the formula card into your notebook.\n"
        "2. Replace each letter with a small whole number and compute the result.\n"
        "3. Write the unit, then check whether the size of the answer makes sense.\n\n"
        f"## Formula reminders\n\n{lines}\n\n"
        "## Worked habit\n\n"
        "Write what is known, write the formula, substitute, and box the answer. "
        "If the result looks unreasonable, check the substitution before moving on.\n"
    )


def rich_body(board: str, standard: int, title: str, topic: str) -> str:
    return (
        f"# {title}\n\n"
        f"Original notes for {board} Standard {standard}. Written for MathGuide, not copied from a textbook.\n"
        f"{RICH_BODY[topic].strip()}\n"
    )


def build_catalog() -> list[dict]:
    chapters: list[dict] = []
    for board, table in (("CBSE", CBSE), ("GSEB", GSEB)):
        for standard, items in table.items():
            for number, (title, topic) in enumerate(items, start=1):
                info = TOPICS[topic]
                formulas = info["formulas"]
                summary = info["summary"]
                if info.get("rich"):
                    content = rich_body(board, standard, title, topic)
                else:
                    content = short_body(board, standard, title, summary, formulas)
                chapters.append(
                    {
                        "board": board,
                        "standard": standard,
                        "chapter_number": number,
                        "title": title,
                        "topic": topic,
                        "summary": summary,
                        "formulas": formulas,
                        "content_md": content,
                    }
                )
    return chapters


def aliases_for(topics: set[str]) -> set[str]:
    words: set[str] = set()
    for topic in topics:
        info = TOPICS.get(topic)
        if not info:
            continue
        for alias in info.get("aliases", []):
            words.add(alias.lower())
    return words
