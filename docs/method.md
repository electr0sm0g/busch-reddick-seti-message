# The Busch–Reddick test message: transcription, key, checks and results

Source:

- M. W. Busch and R. M. Reddick, "Testing SETI Message Designs",
  [arXiv:0911.3976](https://arxiv.org/abs/0911.3976) (2009; three versions, the last of
  14 December 2009). The PDF has 78 pages: the paper (pages 1–8), "Test Message, Decoded"
  (pages 9–34), "Key for Encoding the Test Message" (page 35) and "Test Message, Encoded"
  (pages 36–78).

Programs: `python -m brdecode check` and `python -m brdecode blind`.
Output: [results/check.txt](../results/check.txt),
[results/blind.txt](../results/blind.txt).

**The message is not a received signal.** The paper describes an experiment between two
people: one of them wrote the message, the other decoded it without the key.

It is analysed here in four steps: transcribe, find the key from the message alone,
evaluate every statement by program, list what is wrong in the source. The same method was
applied to the "extraterrestrial" practice messages of the *NSA Technical Journal* in a
[companion repository](https://github.com/electr0sm0g/nsa-extraterrestrial-messages).

## What the authors published, and what is added here

The authors published the message three times over: as digits, as a key, and as the
decoded text in ordinary notation. Their paper reports that the second author decoded the
message by hand in about twelve hours, and that of five students who tried for an hour,
three identified the delimiters and two of those also `=`, `≠` and the integers. The copy
she worked from lacked the first 10–20% of the message and about 2% of the rest, to
imitate a signal found late and received with gaps; the programs here read all of it.
Nothing below "solves" the message for the first time.

What we did not find in any earlier publication (the search and its limits are in
[prior-work.md](prior-work.md)):

- a check of the message by program: every one of its 738 statements read and given a
  verdict;
- a list of what is wrong in it, with positions: 74 entries, from four missing brackets
  to a planet whose year contradicts its own orbit;
- the observation that the published digits and the published decoded text are **not the
  same message**. Most of the defects of the digits (49 of the 74 entries) are absent from
  the authors' text: they were presumably made when the text was turned into digits.
  Twenty-one are in the text as well;
- a set of mechanical tests showing that the word length, the brackets, the notation of
  numbers, the four relations and the six operators follow from the digits without any key;
- corrections to the authors' key: the word they call *h* is used as *ħ*, one of its
  examples of numbers is wrong and another has no figure, and one word is not listed.

## 1. Transcription

The paper was submitted to arXiv as a PDF only; there is no TeX source. The PDF has a text
layer, so the digits were not typed or read by OCR.

- The text of pages 36 to 78 was extracted twice, with two independent programs (pypdf
  and Apple PDFKit), from two versions of the paper (v1 and v3; v2 is the same file as v3,
  byte for byte). The four extractions give the same sequence of groups.
- A third reader, written for this repository with the Python standard library only
  (`brdecode/extract.py`), gives the same sequence again from each version. It is the one
  that readers run.
- As printed: groups of 8 digits, 7 groups to a line; 46 lines on page 36, 48 on each of
  pages 37 to 77, 21 on page 78. That is **2035 lines, 14,245 groups, 113,960 digits**.
  The paper gives the length of the message as 113,960 "quads", so nothing is missing.
- The digits are the authors' work and are not redistributed here. The command
  `python -m brdecode extract` writes them to `data/busch_reddick_message.txt` from the
  PDF, with the printed lines and the pages marked, and only if their SHA-256 is that of
  the transcription used for the results (see [data/README.md](../data/README.md)).
  Nothing in the file is corrected.
- A position is written `p46.30.5`: page 46 of the PDF, line 30, group 5.

SHA-256 of the PDF files used: v1
`46319369c0d086524c59ec23db9ea73b60c2c6447652c90ffc497b53be251ce1`, v2 and v3
`0c462605022ee8d9246a42c74046b4760f08d69bdd16189ac85aee57f5f73a5f`. The PDF is not
redistributed here.

**Checksum-like structure.** The message has no checksum, but it has redundancy, which
serves the same purpose for a transcription. It consists of 486 top-level items, which are
copies of 162: every item is sent two, three, four or six times. All copies of an item
are identical word for word, with one exception: in the two copies of the entry for
hydrogen, one word differs (`10000010` at p47.32.6, `10000001` at p67.12.2), so the
programs count 163 distinct items. Since both
extractions of both versions show the same difference, it is in the source.

An item is sent three times on average (486 / 162), as the paper says. The long items are
sent less often than the short ones, however, so the message is not three times as long as
it would be without repetitions, but 2.28 times: the 163 distinct items have 6252 words,
that is 100,032 bits (6067 words and 97,072 bits with one version of hydrogen). The "true
length" of about 75 kilobits in the paper is the total divided by three.

Ten groups contain the digits 5 or 6, which do not exist in base 4 (pages 46 and 57).
They are in the PDF and they are a defect of the source (E2 in [errata.md](errata.md)).

## 2. The language

A word is eight base-4 digits. Its first digit is its class.

| Words | Meaning |
|---|---|
| `00000000`, `00010000` | opening and closing bracket |
| `00020000` | separator between arguments |
| `01020000` | radix point: `A . B` is A + B/4⁷, and B always has seven digits |
| `01000001`, `01000100`, `01001001`, `01001010` | `=`, `≠`, `≥`, `≤`, written between their operands |
| `01111110` | "is given the value": `( x := 5 )` opens a block of statements about x |
| `01222210` | "or", between two bracketed statements, or between the isotopes that a molecule may contain |
| `01001000`, `01010000`, `01100000`, `01000200`, `01000002` | add, mul, sub, div, pow, written before a bracketed list of arguments |
| `01000030` | multiplication by the imaginary unit, one argument |
| `1ddddddd` | the non-negative integer ddddddd in base 4 |
| `2ddddddd` | its negative |
| `30dddddd` | a variable (20 in the message) |
| `31dddddd` | a name (88 in the message) |

Every statement is enclosed in brackets: `( add ( 2 , 2 ) = 10 )` says 2 + 2 = 4.
Large and small numbers are written as a product with a power of ten, and ten is `22`:
`mul ( mul ( 3.3233322 , pow ( 22 , -131 ) ) , T_Pl )` is 3.9371 × 10⁻²⁹ Planck temperatures.
Physical quantities are multiples of Planck units, except the charges and masses of the
three particles, which are given by the constants named after them (`q_e`, `m_p`, …).

The 88 names are 2 numbers (e, π), 20 physical constants and units, 3 particles,
20 nuclides, 13 molecules, 19 properties (mass, radius, orbital period, …) and 11 words
for the Sun, the planets and the Moon. The full table is at the head of
[results/check.txt](../results/check.txt).

A second kind of item is the *record*: a name, `=`, and a bracketed list of statements
about it.

```
( Jupiter = ( ( mass = … ) ( temperature = … ) ( radius <= … ) ( radius >= … ) … ) )
```

## 3. What the message says

| Pages (first copy) | Content | Distinct statements |
|---|---|---|
| 36–40 | integers; `=`, `≠`, `≥`, `≤`; addition; variables and assignment; multiplication, subtraction, division; fractions; powers and roots; the imaginary unit; "or"; the quadratic formula; e, π and Euler's identity | 1–93 |
| 44–45 | α, the proton–electron mass ratio, the gravitational coupling constant; the masses of the electron, proton and neutron; the Planck units and the relations between them | 94–114 |
| 45–46 | the Sun: mass, temperature, luminosity, radius, age, planets, composition | 115–121 |
| 46–51 | two identities about sums of several terms; proton, electron, neutron; 20 nuclides from ¹H to ⁵⁶Fe, with composition, mass and, for hydrogen, the Bohr radius, the ionisation energy and five spectral lines; 13 molecules | 122–190 |
| 57–64 | Mercury to Neptune and the Moon: mass, temperature, radius, orbit, rotation, composition, atmosphere; two words stated of the Earth only | 191–288 |

The rest of the stream repeats these blocks. The numbers in the last column are those of
the listing in the results file; number 289 is the second copy of the hydrogen lines,
which differs from the first in one word.

## 4. How the key was found

**Order of work.** The pages of digits (36–78) were analysed first. The paper, the decoded
text and the key (pages 1–35) were read only after the key below had been written down and
the programs had run; the key section of the results file is, character for character,
the one recorded at that moment, and the totals of the verdicts are the same. This is a
statement about procedure that a reader cannot verify. It is also not a blind test in the
sense of the paper: it was known from the abstract and from the title what kind of message
this is, the paper prints the digits in groups of eight, and whoever analyses it today
knows arithmetic and physics. The part of the claim that does not rest on good faith is
the command `python -m brdecode blind`, which uses no key and can be rerun.

**The five tests of the command `blind`.**

1. *Word length.* For every length from 1 to 32 digits and every offset, the stream is cut
   into blocks and the length of a two-part code is computed (a dictionary of the distinct
   blocks, then the blocks with an ideal code). The minimum is at 8 digits, offset 0:
   75,015 bits, with 394 distinct words. The next best length is 16 digits, 5,150 bits
   longer.
2. *Brackets.* Among the twelve most frequent words, 37 ordered pairs out of 132 can be
   read as "open, close" without the depth ever becoming negative. One pair returns to
   depth zero 256 times, `00000000 … 00010000`; the next best returns six times.
3. *Kinds of words.* Apart from the two brackets, class 0 has 14 words. Counting what
   stands before and after each of them separates six that are followed by a bracket
   (operators in prefix position), six that stand between two operands (relations and
   connectives), one separator and one word that stands between two numbers (the radix
   point).
4. *Numerals and relations.* 62 distinct statements contain no name and no variable; 21 of
   them are two numbers and one word. A number word is tried in 24 readings (bases 4, 5, 8
   and 10; most or least significant digit first; three ways of marking the sign), and
   each relation word in the roles `=`, `≠`, `<`, `>`, `≤`, `≥`. Under 8 of the 24 readings
   every relation word has exactly one strongest admissible role.
5. *Operators.* Under each surviving reading every operator word is tried in a menu of
   roles and the true statements are counted. The best reading is base 4, most significant
   digit first, sign in the first digit: **61 of 62** statements true; the next best has 58.
   Under it each operator has one best role, which is the one in the table above: add 12
   of 13, mul 7 of 7, sub 3 of 3, div 8 of 8, pow 6 of 6, "times i" 4 of 4. The one
   statement that stays false is false in the source (E11 in [errata.md](errata.md)).

These tests do not settle the two words `01111110` and `01222210`, which never stand
between two numbers. They were read from the blocks that use them: `( x := 1 ) ( x = 1 )
( add ( x , 1 ) = 2 ) ( x != 1221 )` fixes the first, and `( pow ( x , 2 ) := 1 )
( x = 1 ) or ( x = -1 )` the second.

**Names.** Names were identified by hand from the statements that use them, and each
identification was then tested by the checker, which evaluates every statement with its
physical dimension:

- e and π by their stated values and by `pow ( e , im ( pi ) ) = -1`;
- α by its value and its reciprocal; the mass ratio, the masses and the Planck units by
  the 21 relations of pages 44–45, of which 16 hold, 14 of them to the precision of their
  figures and two (α, p44.41.4, and the proton mass, p45.7.5) within the 5 parts in 10⁴
  allowed in section 6; the other five are defects E14 to E18 of [errata.md](errata.md);
- the eight names that the message uses without defining them (ħ under two words, c, G,
  the elementary charge, ε₀, the Boltzmann constant, and one planet word) by their place
  in those relations;
- particles, nuclides and molecules by their composition (`add ( mul ( 2 , proton ) ,
  mul ( 2 , neutron ) , mul ( 2 , electron ) )` is ⁴He) and their masses;
- properties by the dimension and the size of their values; the Sun, the planets and the
  Moon by those values.

No exhaustive search over other assignments of the names was made. Two names could not be
read: `31003111` and `31003112` are stated of the Earth only, without a value, and never
used again.

## 5. Comparison with the authors' key

The key on page 35 of the paper lists 103 words. All of them occur in the message, and the
message has one word that the key does not list (`31330100`, see E9 in
[errata.md](errata.md)).

| | Words |
|---|---|
| Reading found from the digits agrees with the key (14 by the command `blind`, 86 by hand) | 100 |
| Taken from the key: `31003111` "Life", `31003112` "Humanity" | 2 |
| Differs from the key: `31002013` | 1 |

The key calls `31002013` *h* and `31002023` *h_b* (h-bar). The message uses `31002013` in
two statements, the definitions of the Planck mass and of the Planck energy
(p45.10.6 and p45.32.5). Both are true if the word is ħ and false, by a factor
√(2π) = 2.5066, if it is h. In the message the two words therefore have the same value.

The key illustrates the notation of numbers with five examples. One of them is wrong:
`12313101` is given as +1729; by the rule of the message it is 11729. Another is
unfinished: `10000003` is given as `+`, without the figure 3.

## 6. How a statement is checked

**Grammar.** A strict grammar accepts the forms of section 2. A second, tolerant grammar
accepts six irregular forms that occur in the source (for instance an operator written
between its operands, or a digit outside the base) and records each use, so that nothing
is repaired silently.

**Arithmetic.** Integers and fractions are exact rationals. A number with a fraction word
is taken as exact to one unit of its last base-4 digit (4⁻⁷), and the tolerance of a
statement is the effect of that uncertainty on the difference of its two sides. Roots and
powers with fractional exponents are floating-point; a negative base gives the principal
complex value.

**Statements with variables** are claims about all numbers. Each is tested with every
combination of the values 1, 2, 3, 5, 1/2, 3/2, −1, −2, −1/2 and 0. A statement that fails
only when a variable is negative or zero is reported as *true for positive values only*.
This refutes false identities with a counterexample; it does not prove the true ones.

**Blocks** such as `( x := 1221 ) ( x != 1 ) ( add ( x , 1 ) = 1222 )` are run as
programs: assumptions bind variables, conclusions are checked. An assumption on an
expression (`pow ( x , 2 ) := 1`) is solved over the domain above, and the conclusion must
name exactly the solutions.

**Physical statements.** Every value carries a dimension (mass, length, time, charge,
temperature). A relation between two different dimensions is *ill-typed*. The relations
between constants are checked with CODATA 2018 values to 5 parts in 10⁴.

**Records.** Each line of a record is evaluated and compared with a reference value:
CODATA 2018 for particles, AME 2020 for nuclides, the NIST Atomic Spectra Database for the
hydrogen lines, the NASA planetary fact sheets (read in December 2026) for the Sun, the
planets and the Moon. Tolerances run from 1 part in 10⁴ (atomic masses) to 5 per cent (the
radius of the proton, the mass of an atmosphere), with 20 per cent for the eccentricities,
which change between editions of the fact sheets; they are listed in
`brdecode/reference.py`. A bound ("temperature ≤ …") is compared with the
extreme value where the fact sheet gives one and otherwise must be consistent with the
typical value: on the right side of it, and within a factor of ten (nine of the bounds are
judged in this way); so is the mass of the atmosphere of Mercury, for which the fact sheet
gives only an upper limit. These are weak tests: a wrong figure can pass them.

The fractions of a composition must add up to 1 to within 0.002. In the atmospheres of
Venus, the Earth and Mars, each gas above one per cent must also agree with the fact sheet
to within 20 per cent. The other four compositions (the Sun, the atmosphere of Mercury, the
Earth itself, Jupiter) are not compared with any reference: "agrees" then means only that
the sum is right.

A line that does not have the dimension its property requires, or does not agree with its
reference, is read again under four hypotheses, alone and combined:

| Hypothesis | Meaning |
|---|---|
| plus | every two-argument `add` stands for `mul` |
| sign | the exponent of ten has the wrong sign |
| unit | another Planck unit was meant |
| si | the figure was left in SI units |

The smallest set of hypotheses that restores agreement is reported, and the line is marked
*agrees after* that reading. The hypotheses are reported as defects of the source; they are
not used to make the message look better than it is.

**Repairs.** For a false or unparsable statement the program searches for the smallest
change that makes it true: another operator in one place or in all places, one digit, or
one closing bracket moved. (Digits are not tried in the relations between physical
constants: at a tolerance of 5 parts in 10⁴ several digits would do.) For a record line
that differs from its reference it searches for a single digit that would bring the line
within its tolerance. Such a repair is a possibility, not a diagnosis (section 7).

**Audits** over the whole message: balance of brackets; digits outside the base; copies of
an entry that differ; names used but never defined; pairs of bounds that exclude each
other; the composition of each nuclide against its mass; and the third law of Kepler,
computed from the stated masses, semi-major axes and periods.

| Verdict | Meaning |
|---|---|
| TRUE | holds: exactly, or for every case of the domain, or to the precision of its figures |
| TRUE-POSITIVE | an identity that holds for positive values only |
| FALSE | does not hold |
| DEFINITION | the composition of a nuclide or a molecule |
| FACT | a relation between bodies ("orbits: Sun") |
| STATED | a bare word with no value (the two words about the Earth) |
| AGREES | a record line that agrees with the reference as written |
| AGREES-AFTER | agrees only under one or more of the four hypotheses |
| DIFFERS | differs from the reference under every hypothesis |
| ILL-TYPED | the two sides have different dimensions |
| MALFORMED | cannot be parsed |
| UNREADABLE | parsed, but a number has no value |

## 7. Results

| Verdict | All 738 statements | The 289 distinct ones |
|---|---|---|
| TRUE | 351 | 102 |
| TRUE-POSITIVE | 6 | 2 |
| FALSE | 31 | 10 |
| DEFINITION | 66 | 33 |
| FACT | 22 | 11 |
| STATED | 4 | 2 |
| AGREES | 75 | 38 |
| AGREES-AFTER | 142 | 71 |
| DIFFERS | 25 | 13 |
| ILL-TYPED | 3 | 1 |
| MALFORMED | 11 | 5 |
| UNREADABLE | 2 | 1 |

Of the 289 distinct statements, 186 are accepted as written (TRUE, DEFINITION, FACT,
STATED, AGREES; four of them in an irregular form that the program records), 2 hold for
positive numbers and fail for negative ones, 71 agree with the reference only after a
correction that the program names, and 30 are false, different from the reference,
ill-typed, unparsable or unreadable. The five unparsable ones become readable when closing
brackets are moved (two in the quadratic formula, one in each of four record lines): the
formula is then true, three of the lines then agree with the reference, and the fourth,
the mass of ²H, is then 0.13 per cent too small.

"Accepted" means that nothing is wrong with the statement taken alone. Two of the 186 are
on the list of defects because of what another statement says: the composition of ²³Na,
which does not fit the mass given in the next line (E25), and the list of the planets,
which names Mercury by a word that has no entry (E9).

The reading and the verdict of each of the 289 statements are printed in the
[README](../README.md#the-plain-text), in a section that the programs write
themselves. The defects are listed with positions in [errata.md](errata.md), and
with every copy in the results file. The listing has 74 entries. One slip of the authors
can appear under more than one heading (the semi-major axis of Mercury is both a value
that differs from the reference and a contradiction of the third law), and one entry can
cover many words (the `add` for `mul` of a whole planet), so 74 is the length of a list,
not a count of independent errors.

The most systematic defect: in the records of the proton, the eight planets and the Moon,
every multiplication is written with the word for addition, and every period is given in
Planck temperatures instead of Planck times (the two words differ in one digit:
`31002100` and `31002103`). The records of the Sun, the nuclides and the molecules do not
have this defect.

**The third law of Kepler.** The paper says that the distances and periods of the planets
follow Kepler's third law. The program computes the period from the stated semi-major axis
and the stated masses and compares it with the stated period. Read literally, no planet has
a period at all (it is given in Planck temperatures), so the figures compared are those
obtained after the corrections of section 6: `add` read as `mul`, Planck time for Planck
temperature, and the sign of the exponent reversed for the mass of the Sun, the axis of
Venus and the period of Mercury. Those signs were chosen because the values then agree
with the fact sheets, so for these lines the test is not independent of them. What remains
is this:

| Body | Stated period / period from the third law |
|---|---|
| Earth, Mars, Jupiter, Saturn, Uranus, Neptune, Moon | within 0.3 per cent of 1 |
| Venus | 0.8613 |
| Mercury | 10¹²⁰ |

For Venus the period is wrong (one digit; the authors' text has the right figure). For
Mercury the semi-major axis is wrong (its power of ten; the authors' text has the same
figure), and the stated period, once corrected, is right: it corresponds to 5.791 × 10¹⁰ m.

**One-digit repairs.** The program proposes a one-digit repair for six record lines. The
authors' text decides three of them in favour of the repair (the period of Venus, the
nitrogen of the Earth's atmosphere, the mass of Uranus: the text has the repaired value)
and three against it (the temperature of the Sun, the mass of the Moon's atmosphere, the
nitrogen of Mars: the text has the same figure as the digits, or another one). The
temperature of the Sun is the clearest case: the message says 3.9371 × 10⁻²⁹ Planck
temperatures, which is 5578 K, where the prose of the paper says 5778 K. The slip is one
decimal digit, made before the conversion, and no single base-4 digit explains it.

## 8. The decoded text and the digits are two different messages

The authors' decoded text (pages 9–34) was compared with the digits statement by statement
after the analysis above was finished. For each defect found in the digits, the file
`brdecode/authors.py` records what the text has at the same place, with the
page, and the report prints it. Four cases are distinguished:

| Origin | Meaning | Entries |
|---|---|---|
| encoding | the text is right, or different: the defect was made in turning it into digits | 49 |
| text | the text has the same defect | 21 |
| both | the text has one defect and the digits add another | 2 |
| design | the form is what the authors intended, as their text shows | 2 |

Examples of *encoding*: the four identities about division are right in the text, with
`*` where the digits have the word for addition; the text is in decimal and ten exponents
(−5 and −6) were copied into the digits unconverted, which is where the digits 5 and 6
come from; the four brackets missing at the end of the entry for ⁵⁶Fe in the digits are in
the text.

That these defects arose in the encoding is an inference. The printed text is not exactly
what was encoded: it gives e as 2.78183 and √5 as 2.2, and the digits have better values.

Examples of *text*: `e^(iπ/2) = i(−1)` (it is i); the Planck length given as 2Gm/c² (it
is Gm/c²); the brackets of the quadratic formula, which put the exponent 1/2 inside the
subtraction; the radius of the Earth, a thousand times too large; the two bounds on the
mass of the Earth's atmosphere, which are in kilograms and exclude each other.

The comparison also shows differences that no check of the digits can find, because the
digits are right or merely different. The report lists them in eighteen entries:

- Nine are figures. The text gives e as 2.78183 where the digits have 2.71826. The
  abundance of ¹⁸O in the Sun and the argon of the Earth's atmosphere differ by about 4
  per cent. In six other values only the last digits differ, by less than 1 per cent: 1/α,
  the mass of the proton, the red line of hydrogen, the silicon of the Earth, the oxygen
  of the air and the hydrogen of Jupiter.
- One is a matter of rounding: the text has fewer decimals for 1/3, √2 and √5.
- Four concern whole statements. Two statements of the text are not in the digits at all,
  the first statement about α is written in another form, and the text changes the last
  statements of the block of constants from one copy to another.
- Four are brackets missing or misplaced in the text where the digits are right.

The number of copies differs too. The text has five copies of the first block where the
digits have six, and five copies of the four statements about mixed numbers where the
digits have four.

The comparison itself needs the decoded text, which is not redistributed here, so it is
not reproduced by the programs: the table of origins is data, and each line of it can be
verified by opening the PDF at the page given.

## 9. Limitations

- The reference values are today's. The authors used the values of 2009, and some have
  changed since (the proton radius, the solar temperature and luminosity). Tolerances were
  set wide enough for those changes; a figure that was right in 2009 and is outside the
  tolerance now would be reported as a difference. Twelve of the 13 differences listed
  are off by more than any revision. The thirteenth, the mass of the Moon's atmosphere,
  may be a difference of source.
- Statements with variables are tested on a finite domain (section 6).
- The identification of the names is not the result of a search (section 4).
- The blind tests use finite menus: 24 readings of a number, six relation roles, a fixed
  list of operator roles. A reading outside the menus is not excluded. They also take for
  granted that words are classed by their first digit (0 for signs, 1 and 2 for numbers, 3
  for names and variables) and that a fraction word has seven digits.
- The comparison with the decoded text was made once, with the help of a script and by
  eye. It is recorded as data and is not covered by the test suite beyond its consistency
  with the defects found.
- Only the arXiv version of the paper was read. The printed chapter (in *Communication
  with Extraterrestrial Intelligence*, ed. D. A. Vakoch, 2011) may differ.
- The digits are not in the repository, so nothing here can be rerun without the PDF of
  the paper, and the automatic tests on GitHub run without the tests that need the digits.
  If arXiv ever serves a file with other digits, the extraction says so and writes
  nothing.

## 10. Reproducibility

The figures quoted in the README and in these documents are produced by the programs. The
tests assert the main ones, compare the sentences of the README with the results, and
compare the files in `results/` with the output, character by character. The one exception
is marked where it occurs: the comparison of the digits with the authors' decoded text
(section 8), which is recorded as data because that text is not redistributed. The
programs use the Python standard library only and run in about ten seconds in total, once
`python -m brdecode extract` has written the digits (section 1). The files in `results/`
are their unedited output. The section "The key and the plain text" of the README is
written by `brdecode/solutions.py`, and `tests/test_readme.py` fails if the two ever
differ.

---

Author and contact: Etienne Lacoche, <etienne.lacoche@pm.me>
