# Errata for the Busch–Reddick test message

M. W. Busch and R. M. Reddick, "Testing SETI Message Designs",
[arXiv:0911.3976](https://arxiv.org/abs/0911.3976) (2009).

A position `p46.30.5` is page 46 of the arXiv PDF, line 30, group 5. Each defect is given
at its first copy; the message repeats every item, and the section "DEFECTS OF THE SOURCE"
of [results/check.txt](../results/check.txt) gives every copy. The column "Authors' text"
says what the authors' own decoded text (PDF pages 9–34) has at the same place: **right**
means that the defect was made when the text was turned into digits, **same** that the
text has it too. That column is a comparison made by reading the PDF; the rest is
reproduced by the programs. We found no earlier list of errors in this message (see
[prior-work.md](prior-work.md)). The method is in [method.md](method.md).

The 44 points below are numbered for reference. E1 to E35 are defects of the message; the
programs' own listing has 74 entries for them, because it lists a slip once for each body
or statement that has it (E19 is ten entries) and under each check that finds it. E36 to
E44 are about the key, the decoded text and the paper.

## I. Structure and notation of the encoded message

| # | Where | Problem | Authors' text |
|---|---|---|---|
| E1 | p50.46.2 and p70.25.5 | four closing brackets are missing at the end of the entry for ⁵⁶Fe, in both copies; the stream has 2753 opening and 2745 closing brackets | right: the four brackets are there (another one is missing, in the line of the composition) |
| E2 | p46.30.5, p46.33.3, p46.36.1, p46.38.6, p46.44.2 and the second copy on p57 | ten words contain the digits 5 or 6, which do not exist in base 4 (`20000005`, `20000006`): exponents of ten in the composition of the Sun, left in decimal | the text is decimal |
| E3 | p39.14.3 | in the product of two complex numbers the subtraction is written between its operands, against the grammar of the message | same |
| E4 | p45.8.7 | the fraction word of the proton mass has the class digit of negative numbers: `22233133` for `12233133` | right |
| E5 | p47.9.4 | radius of the proton: the word for the imaginary unit (`01000030`) stands for the radix point (`01020000`) | right |
| E6 | p63.6.7 | eccentricity of Saturn: the name of Saturn (`31131200`) stands where the fraction digits belong, and the value is lost | right: 0.05415 |
| E7 | p39.26.4 | the quadratic formula: in both roots the exponent 1/2 is inside the brackets of the subtraction, which then has three arguments; moving one bracket in each root makes the block true | same |
| E8 | p47.45.4, p47.48.5, p48.7.4, p48.15.1 | mass and binding energy of ²H, mass of ³He, mass of ⁴He: a bracket closes after the mantissa, `mul ( mul ( x ) , pow ( … ) ) , unit` | same |
| E9 | p46.12.3 and p57.25.5 | Mercury has two words: `31130100` in the Sun's list of planets and in the key, `31330100` at the head of its own entry | the key has one word |

## II. Arithmetic and algebra

| # | Where | Problem | Authors' text |
|---|---|---|---|
| E10 | p37.45.7, p37.48.1, p38.2.2, p38.5.6 | four identities about division have the word for addition where multiplication is needed: (x + y)/y = x, (x + y)/x = y, (x/y)/a = x/(y + a), (x/y)/(a/b) = (x + b)/(y + a) | right: `*` |
| E11 | p38.23.7 | 2.3333 + 5.6667 = 24: the right side is `120` for `20` (one digit, at p38.25.5) | right: 8 |
| E12 | p40.11.4 | e^(iπ/2) = i·(−1); it is i | same |
| E13 | p38.33.1, p38.40.4 | √(x·x) = x and (x^y)^a = x^(y·a) are stated for all numbers and fail for negative x | same |

## III. Constants and units

| # | Where | Problem | Authors' text |
|---|---|---|---|
| E14 | p44.43.2 | proton–electron mass ratio written as 1809.153; it is 1836.153 | right |
| E15 | p45.2.4 | m_p = 1809.153 m_e: the same wrong figure | right |
| E16 | p45.4.2 | m_n = 1839.684 m_e; it is 1838.684 (one digit, `10130233` for `10130232` at p45.4.7) | right |
| E17 | p45.22.6 | Planck length given as 2·G·m_Pl/c², twice its value | same |
| E18 | p45.26.3 | Planck charge given as m_Pl·2π·(G·ε₀) to the power `0.0000011` (5/4⁷, for 0.5): the two sides do not have the same dimension | has 0.5; and 2π where 2·√π is needed |

## IV. Records: systematic defects

| # | Where | Problem | Authors' text |
|---|---|---|---|
| E19 | the entries of the proton (from p47.6.7), of the eight planets and of the Moon (p57.26.1 to p64.11.6) | every multiplication is written with the word for addition (`01001000` for `01010000`): 198 words in each of the two copies | right: `*` |
| E20 | orbital and rotation periods of the eight planets and of the Moon (first at p57.42.6) | Planck temperature (`31002100`) for Planck time (`31002103`): 18 words in each copy | right |
| E21 | p45.44.2 (mass of the Sun), p57.42.6 and p57.45.7 (periods of Mercury), p58.20.3 and p58.23.4 (radius and semi-major axis of Venus), p60.29.6 (upper temperature of the Moon) | the exponent of ten has the wrong sign | right |

## V. Records: single values

| # | Where | Problem | Authors' text |
|---|---|---|---|
| E22 | p45.47.3 | temperature of the Sun: 3.9371 × 10⁻²⁹ Planck temperatures, which is 5578 K; the paper says 5778 K | same |
| E23 | p47.18.6 | mass of ¹H: 7.6815 × 10⁻²⁰ Planck masses, less than the mass of the proton given at p45.7.5 | same |
| E24 | p49.15.5 | mass of ¹⁷O: 19.25 u | right |
| E25 | p50.1.7 | ²³Na written as 10 protons, 13 neutrons, 10 electrons | right: 11, 12, 11 |
| E26 | p57.38.5 | semi-major axis of Mercury: 3.58293 × 10⁻³⁵ Planck lengths, wrong by 80 orders of magnitude, and in contradiction with the period of Mercury by the third law of Kepler | same |
| E27 | p58.27.5 | orbital period of Venus: one digit (`10121320` for `12121320` at p58.28.7); 0.8613 of the period that follows from its semi-major axis | right |
| E28 | p59.18.2, p59.21.3 | both bounds on the radius of the Earth are 1000 times too large | same |
| E29 | p59.36.5 | composition of the Earth: the mass fractions add up to 1.0195 | same |
| E30 | p59.45.6, p59.48.7 | mass of the Earth's atmosphere: the two figures are in kilograms though written as multiples of the Planck mass, and the upper bound is the smaller of the two | same |
| E31 | p60.4.1 | Earth's atmosphere: nitrogen 0.52771 for 0.77771 (one digit, `12013012` for `13013012` at p60.5.7); the fractions add up to 0.7496 | right |
| E32 | p61.6.2 | mass of the Moon's atmosphere: 7108 kg, against about 25,000 kg in the NASA fact sheet | same |
| E33 | p61.41.2 | atmosphere of Mars: nitrogen 0.01605, and the fractions add up to 0.9876 | has 0.017 |
| E34 | p63.15.2 | mass of Uranus: the power of ten is written `pow ( 2 , … )` for `pow ( 22 , … )` (one digit, at p63.17.1) | right |
| E35 | p67.8.3 | second copy of ¹H: the wavelength of the red line of hydrogen has the mantissa 1.0608 where the first copy (p47.28.7) has 4.0608 (`10000001` for `10000010` at p67.12.2), a quarter of the right value | right in both copies |

E32 may be a difference of source and not an error: we do not know where the authors took
their figure. E2, E19 and E20 are of one kind: the decoded text was not converted
consistently into digits.

## VI. The key, the decoded text and the paper

| # | Where | Problem |
|---|---|---|
| E36 | key (PDF page 35) | `31002013` is listed as *h* and `31002023` as *h_b*. The two statements that use `31002013` (p45.10.6, p45.32.5) are true for ħ and false for h |
| E37 | key | the example `12313101` is given as +1729; it is 11729 (1729 is `10123001`). The example `10000003` has a plus sign and no figure; it is +3 |
| E38 | key | the word `31330100` (E9) is not listed |
| E39 | decoded text (PDF page 11) | e is given as 2.78183; the digits have 2.71826 (p40.9.4) |
| E40 | paper (PDF page 3) | the example `( 10031242 01000100 10031243 )` contains the digit 4; the message has `10031212`, `10031213` (p36.7.4) |
| E41 | paper (PDF page 5) | the blocks that define =, ≠ and + are said to be given five times; in the digits the first ten statements are sent six times and the statements about addition three times |
| E42 | paper (PDF page 6) | the periods and distances of the planets are said to follow Kepler's third law; even with E19, E20 and E21 corrected, Mercury and Venus do not (E26, E27) |
| E43 | paper (PDF pages 2 and 5) | the message is said to be three times as long as its content, which gives a "true length" of about 75 kilobits. An item is sent three times on average, but the long ones less often: without repetitions the message has 6252 words, 100,032 bits |
| E44 | paper (PDF page 5) | the composition of the Sun is said to include magnesium, and more than one isotope of helium; neither the digits (p46.14.6) nor the decoded text has magnesium or ³He there |

---

Author and contact: Etienne Lacoche, <etienne.lacoche@pm.me>
