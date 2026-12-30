# The Busch–Reddick SETI test message, machine-checked

In 2009 Michael W. Busch wrote a test message for a hypothetical interstellar
transmission, and Rachel M. Reddick decoded it without the key, by hand, in about twelve
hours. Their paper, "Testing SETI Message Designs"
([arXiv:0911.3976](https://arxiv.org/abs/0911.3976)), prints the message as 113,960
base-4 digits, the key, and the whole message decoded.

**The message is not a received signal.** It is an experiment between two people, and the
paper says so.

The authors solved their own message, and nothing here does that for the first time. This
repository checks it: a program reads the digits, evaluates every statement and lists
what is wrong in the source. It contains:

- a program that takes the digits of the message out of the PDF of the paper; the digits
  themselves are the authors' work and are **not redistributed here** ([`data/`](data/)),
- programs that read the whole message, give every statement a verdict, and find its
  structure, numerals and operators again without being given the key
  ([`brdecode/`](brdecode/), Python standard library only),
- the full output of those programs ([`results/`](results/)),
- the method and the results in detail ([docs/method.md](docs/method.md)), the defects of
  the source with their positions ([docs/errata.md](docs/errata.md)), and what was already
  published ([docs/prior-work.md](docs/prior-work.md)),
- the key and the reading of every statement, written by the programs,
  [below](#the-key-and-the-plain-text).

| | |
|---|---|
| The message | 14,245 words of eight base-4 digits; 738 statements, of which 289 are distinct |
| Accepted as written | 186 of the 289 |
| True for positive numbers, false for negative ones | 2 |
| In agreement with reference values only after a named correction | 71 |
| False, unparsable, ill-typed, unreadable or different from the reference | 30 |
| Defects of the message, with positions | a listing of 74 entries, summed up in 35 numbered points; 9 more points are about the key, the decoded text and the paper |
| The key, worked out from the digits (14 words by program, the others by hand) | agrees with the authors' key on 100 of its 103 words |

## Quick start

No installation and no dependencies: a copy of this repository and Python 3.9 or later.

```bash
git clone https://github.com/electr0sm0g/busch-reddick-seti-message.git
cd busch-reddick-seti-message
```

The programs need the digits of the message, which are not in the repository. One command,
run once, writes them to `data/` from the PDF of the paper. It makes one request to
arxiv.org and keeps only the digits:

```bash
python3 -m brdecode extract --download
```

or, from a copy of the PDF that you downloaded yourself:

```bash
python3 -m brdecode extract PAPER.pdf
```

It reads the PDF with the standard library, checks the layout of the 43 pages of digits,
and compares their SHA-256 with that of the transcription from which the results here
were computed. Then:

| Command | What it does |
|---|---|
| `python3 -m brdecode check` | evaluates every statement and lists every defect (about 10 seconds) |
| `python3 -m brdecode blind` | finds the word length, the brackets, the numerals and the operators, with no key given |
| `python3 -m brdecode all` | both |
| `python3 -m brdecode.solutions` | prints the section "The key and the plain text" of this README |
| `python3 -m unittest discover -s tests` | runs the 45 tests, which assert the results quoted in this README |

On Windows the command is `python` or `py` instead of `python3`. The rest of the
documentation writes `python`.

Without the digits, 29 of the 45 tests are skipped and say so. The automatic tests run on
GitHub do not download the paper, so they are run in that reduced form.

## What the message says

The message is a stream of 14,245 words of eight digits. It builds arithmetic from
`0 = 0` up to Euler's identity, defines the Planck units, and then describes particles,
20 nuclides, 13 molecules, the Sun, the eight planets and the Moon, almost all in Planck
units. Every item is sent between two and six times.

A word is one of four things, and its first two digits say which: a sign (a bracket, a
relation, an operator), a number, a variable or a name. An operator comes before its
operands: `add ( 2 , 2 ) = 10` is 2 + 2 = 4, the numerals being in base 4. A large or a
small number is a product with a power of ten, and nearly every physical quantity is a
multiple of a Planck unit: the temperature of the Sun is written as 3.9371 × 10⁻²⁹ Planck
temperatures.

## Results

Of the 289 distinct statements, 186 are accepted as written: they are true, they agree
with a reference value, or they are definitions and plain facts (which body orbits which).
Two identities hold for positive numbers and fail for negative ones. For the other 101 the
program names what is wrong:

- **71 agree with the reference only after a correction.** The corrections are of four
  kinds, and each is a defect of the source. The largest: in the entries of the proton,
  the planets and the Moon, every multiplication is written with the word for addition
  (198 words in each copy), and every period is given in Planck temperatures instead of
  Planck times.
- **30 are false, unparsable, ill-typed, unreadable or different from the reference.**
  Examples: four identities about division that are false as encoded; a proton–electron
  mass ratio of 1809 for 1836; a solar temperature of 5578 K where the paper says 5778 K.

Other defects leave their statement readable and are listed all the same: four closing
brackets are missing in both copies of the entry for ⁵⁶Fe, and ten words contain the
digits 5 and 6, which base 4 does not have. Two of the 186 accepted statements are defects
in the light of another one: the composition of ²³Na does not fit its mass, and the list
of the planets names Mercury by a word that has no entry.

The paper says that the planets' distances and periods follow Kepler's third law. Even
after the corrections above, Mercury and Venus do not: the period of Venus is 0.8613 of
what its orbit requires, and the semi-major axis of Mercury is wrong by 80 orders of
magnitude.

**The digits and the authors' decoded text are not the same message.** The program's
listing of defects has 74 entries. Compared with the decoded text that the authors
printed, 49 of them are absent from it, so they were presumably made in the encoding, and
21 are in the text too. In 2 cases the text has one defect and the digits add another, and
2 are forms that the authors intended.

**The structure and the arithmetic follow from the digits.** A program that is given no
key finds the word length (8 digits), the two brackets, the separator, the radix point,
the notation of numbers, the four relations and the six operators: 61 of the 62 statements
without names or variables are true under that reading, and the next best reading gives
58. The other words, which are the names, "or" and the sign of assignment, were read by
hand from the statements that use them, and then tested. The whole key agrees with the
authors' key on 100 of its 103 words. Two words ("Life", "Humanity") cannot be read from
the digits. One differs: the word the key calls *h* is used as *ħ*.

Details: [docs/method.md](docs/method.md).

## What was already published, and what is new here

The authors published the key, the decoded text and one blind decoding by hand in 2009.
We searched for anything further in December 2026. The search was limited (see
[docs/prior-work.md](docs/prior-work.md)), so "new" below means "we found no earlier
publication", not "certainly first".

- **Published by the authors:** the message as digits, its key, its decoded text; that it
  can be decoded without the key by a person, in about twelve hours, and from a copy with
  the first 10–20% and about 2% of the rest missing. (Our program reads the whole message.)
- **Not found in any earlier publication:** a check of the message by program; any list of
  errors in the message, in the key or in the decoded text; the comparison of the digits
  with the decoded text; mechanical tests that give the structure, the numerals and the
  operators from the digits; the corrections to the key (*h* for *ħ*, two of its examples
  of numbers, and a word that it does not list); the contradiction with Kepler's third
  law.

## Errors in the source

All are listed with positions in [docs/errata.md](docs/errata.md): 44 numbered points in the
message, the key, the decoded text and the paper. For each point of the message the
list says whether the authors' decoded text has the same defect.

## How the checking works

The stream is cut into words and the words into statements by their brackets. Each
statement is parsed under the key and evaluated: with exact rational arithmetic for closed
formulas (floating point for roots, e, π and *i*), and by substituting every combination
of values from a small domain for formulas with variables. Every physical value carries
its dimension, and a relation between two different dimensions is rejected. Statements
about particles, nuclides, the Sun and the planets are compared with published reference
values, each with its own tolerance; for four of the seven compositions only the sum of
the fractions is judged. A line that fails is read again under four named hypotheses about
the slip that produced it; a line that agrees only under a hypothesis is counted apart,
and the hypothesis is listed as a defect. Finite checking is evidence, not proof; the
domains and tolerances are stated in [docs/method.md](docs/method.md).

## Limitations

- The names of constants, nuclides and planets were identified by hand and then tested;
  no search over other identifications was made.
- The physical values are compared with today's reference values, not those of 2009.
- The comparison with the authors' decoded text is recorded as data and is not reproduced
  by the programs, because that text is not redistributed here.
- The key was worked out from the digits before the authors' key was read. A reader
  cannot verify that order of work; what can be rerun is the command `blind`, which uses
  no key.
- That command does assume that the first digit of a word gives its class (a sign, a
  number, a name) and that the fraction part of a number has seven digits.
- Statements with variables are tested on a finite domain.
- Only the arXiv version of the paper was read, not the printed chapter of 2011.

<!-- solutions:begin (generated by `python -m brdecode.solutions --write`; do not edit by hand) -->
## The key and the plain text

This section is written by `python -m brdecode.solutions` and compared with the program's output by the test suite. The authors published a key and a decoded text themselves; what follows is the reading that the programs make of the digits, and it differs from the authors' text wherever the digits do. Why each reading is the right one is argued in [docs/method.md](docs/method.md).

### The key

A word is eight base-4 digits. The first digit is its class: `0` a sign, `1` a number that is not negative, `2` a negative number, `30` a variable, `31` a name. A number is the value of the other seven digits in base 4: `10000022` is 10 and `20000013` is −7; `10000001 01020000 12000000` is 1.5. An operator comes first, with its operands in brackets: `add ( a , b )`.

| Word | Meaning | Shown below as |
|---|---|---|
| `00000000` | opening bracket | `(` |
| `00010000` | closing bracket | `)` |
| `00020000` | separator of operands | `,` |
| `01020000` | radix point: `A . B` is A + B / 4⁷ | `.` |
| `01222210` | or | `or` |
| `01000001` | equals | `=` |
| `01000100` | is not equal to | `≠` |
| `01001001` | is at least | `≥` |
| `01001010` | is at most | `≤` |
| `01111110` | let: the left side is given the value of the right side | `:=` |
| `01001000` | `add`: sum of two or more operands | `a + b` |
| `01010000` | `mul`: product | `a × b` |
| `01100000` | `sub`: difference | `a - b` |
| `01000200` | `div`: quotient | `a / b` |
| `01000002` | `pow`: power | `a^b` |
| `01000030` | `im`: the operand times the imaginary unit | `i·a` |

### The names

The 88 words of class `31`. The 20 variables, class `30`, are shown as x, y, a, b and so on, in the order in which a statement uses them.

<details>
<summary>The 88 names</summary>

| Word | Shown as | Kind | Meaning |
|---|---|---|---|
| `31000001` | e | number | base of the natural logarithms |
| `31000002` | pi | number | ratio of circumference to diameter |
| `31002000` | alpha | constant | fine-structure constant |
| `31002001` | mp/me | constant | proton-to-electron mass ratio |
| `31002002` | alpha\_G | constant | gravitational coupling constant G me^2 / (hbar c) |
| `31002003` | m\_e | constant | mass of the electron |
| `31002010` | m\_p | constant | mass of the proton |
| `31002011` | m\_n | constant | mass of the neutron |
| `31002012` | m\_Pl | constant | Planck mass |
| `31002013` | hbar | constant | reduced Planck constant; the authors' key says h, and the message uses the word as written here |
| `31002020` | c | constant | speed of light |
| `31002021` | G | constant | constant of gravitation |
| `31002022` | q\_e | constant | charge of the electron (taken as the positive unit) |
| `31002023` | hbar' | constant | reduced Planck constant, under a second name |
| `31002030` | eps0 | constant | electric constant |
| `31002031` | l\_Pl | constant | Planck length |
| `31002032` | q\_Pl | constant | Planck charge |
| `31002033` | E\_Pl | constant | Planck energy |
| `31002100` | T\_Pl | constant | Planck temperature |
| `31002101` | k\_B | constant | Boltzmann constant |
| `31002102` | P\_Pl | constant | Planck power |
| `31002103` | t\_Pl | constant | Planck time |
| `31003001` | proton | particle | proton |
| `31003002` | neutron | particle | neutron |
| `31003003` | electron | particle | electron |
| `31003010` | mass | property | mass |
| `31003011` | charge | property | electric charge |
| `31003012` | radius | property | radius |
| `31003013` | atomic-radius | property | radius of the atom (Bohr radius for hydrogen) |
| `31003020` | ionisation-energy | property | ionisation energy |
| `31003021` | binding-energy | property | binding energy of the nucleus |
| `31003022` | spectral-lines | property | wavelengths of spectral lines |
| `31003023` | temperature | property | temperature |
| `31003030` | luminosity | property | luminosity |
| `31003031` | age | property | age |
| `31003032` | orbited-by | property | bodies in orbit around it |
| `31003033` | semi-major-axis | property | semi-major axis of the orbit |
| `31003100` | eccentricity | property | eccentricity of the orbit |
| `31003101` | orbital-period | property | orbital period |
| `31003102` | rotation-period | property | rotation period |
| `31003103` | orbits | property | body around which it orbits |
| `31003110` | atmosphere | property | atmosphere |
| `31003111` | flag-1 | property | stated of the third planet only, without a value; not readable from the digits, the authors' key says "Life" |
| `31003112` | flag-2 | property | stated of the third planet only, without a value; not readable from the digits, the authors' key says "Humanity" |
| `31020000` | H-1 | nuclide | nuclide H-1 |
| `31020001` | H-2 | nuclide | nuclide H-2 |
| `31020002` | He-3 | nuclide | nuclide He-3 |
| `31020003` | He-4 | nuclide | nuclide He-4 |
| `31020010` | C-12 | nuclide | nuclide C-12 |
| `31020011` | C-13 | nuclide | nuclide C-13 |
| `31020012` | N-14 | nuclide | nuclide N-14 |
| `31020013` | N-15 | nuclide | nuclide N-15 |
| `31020020` | O-16 | nuclide | nuclide O-16 |
| `31020021` | O-17 | nuclide | nuclide O-17 |
| `31020022` | O-18 | nuclide | nuclide O-18 |
| `31020023` | Ne-20 | nuclide | nuclide Ne-20 |
| `31020030` | Ne-21 | nuclide | nuclide Ne-21 |
| `31020031` | Ne-22 | nuclide | nuclide Ne-22 |
| `31020032` | Na-23 | nuclide | nuclide Na-23 |
| `31020033` | Mg-24 | nuclide | nuclide Mg-24 |
| `31020100` | Si-28 | nuclide | nuclide Si-28 |
| `31020101` | S-32 | nuclide | nuclide S-32 |
| `31020102` | Ar-40 | nuclide | nuclide Ar-40 |
| `31020103` | Fe-56 | nuclide | nuclide Fe-56 |
| `31021001` | H2 | molecule | molecular hydrogen |
| `31021002` | H2O | molecule | water |
| `31021003` | O2 | molecule | molecular oxygen |
| `31021010` | O3 | molecule | ozone |
| `31021011` | N2 | molecule | molecular nitrogen |
| `31021012` | NO | molecule | nitric oxide |
| `31021013` | CO | molecule | carbon monoxide |
| `31021020` | CO2 | molecule | carbon dioxide |
| `31021021` | SO2 | molecule | sulphur dioxide |
| `31021022` | NH3 | molecule | ammonia |
| `31021023` | CH4 | molecule | methane |
| `31021030` | C2H6 | molecule | ethane |
| `31021031` | NH4SH | molecule | ammonium hydrosulphide |
| `31130000` | Sun | body | the star |
| `31130100` | Mercury | body | first planet, as named in the list of planets |
| `31330100` | Mercury\* | body | first planet, under the word that heads its entry |
| `31130200` | Venus | body | second planet |
| `31130300` | Earth | body | third planet |
| `31130303` | Moon | body | satellite of the third planet |
| `31131000` | Mars | body | fourth planet |
| `31131100` | Jupiter | body | fifth planet |
| `31131200` | Saturn | body | sixth planet |
| `31131300` | Uranus | body | seventh planet |
| `31132000` | Neptune | body | eighth planet |

</details>

### The plain text

The 289 distinct statements of the 738, in the order of the message, each with the position of its first copy (PDF page, line, group) and the number of copies. Numerals are decimal here, to six figures, and physical quantities are in Planck units. "Entry" is the particle, nuclide, molecule or body that a line describes. 103 of the statements are not accepted as written, and the verdict says why; the 5 that cannot be parsed are given word for word, with numerals in base 4. Values in SI units and reference values are the program's. The complete report, with every copy and every repair, is [results/check.txt](results/check.txt); the defects are listed in [docs/errata.md](docs/errata.md).

<details>
<summary>All 289 distinct statements (289 rows)</summary>

| No. | Position | Copies | Entry | Reading | Verdict |
|---|---|---|---|---|---|
| 1 | p36.1.1 | 6 |  | 0 = 0 | true |
| 2 | p36.1.6 | 6 |  | 1 = 1 | true |
| 3 | p36.2.4 | 6 |  | 2 = 2 | true |
| 4 | p36.3.2 | 6 |  | 3 = 3 | true |
| 5 | p36.3.7 | 6 |  | 671 = 671 | true |
| 6 | p36.4.5 | 6 |  | 0 = -0 | true |
| 7 | p36.5.3 | 6 |  | 1 ≠ -1 | true |
| 8 | p36.6.1 | 6 |  | 1 ≠ 0 | true |
| 9 | p36.6.6 | 6 |  | 870 = 870 | true |
| 10 | p36.7.4 | 6 |  | 870 ≠ 871 | true |
| 11 | p36.8.2 | 4 |  | 2 ≥ 1 | true |
| 12 | p36.8.7 | 4 |  | 1 ≥ 1 | true |
| 13 | p36.9.5 | 4 |  | 17 ≥ 1 | true |
| 14 | p36.10.3 | 4 |  | 341 ≥ 341 | true |
| 15 | p36.11.1 | 4 |  | 1064 ≥ 341 | true |
| 16 | p36.11.6 | 4 |  | 1 ≤ 1 | true |
| 17 | p36.12.4 | 4 |  | 0 ≤ 1 | true |
| 18 | p36.13.2 | 4 |  | -17 ≤ 1 | true |
| 19 | p36.13.7 | 4 |  | -55 ≤ 0 | true |
| 20 | p36.14.5 | 4 |  | 65 ≤ 65 | true |
| 21 | p36.15.3 | 4 |  | -135 ≤ 0 | true |
| 22 | p36.16.1 | 3 |  | 0 + 0 = 0 | true |
| 23 | p36.17.4 | 3 |  | 0 + 1 = 1 | true |
| 24 | p36.18.7 | 3 |  | 0 + 987 = 987 | true |
| 25 | p36.20.3 | 3 |  | 1 + 1 = 2 | true |
| 26 | p36.21.6 | 3 |  | 54 + 1 = 55 | true |
| 27 | p36.23.2 | 3 |  | 159 + 651 = 810 | true |
| 28 | p36.24.5 | 3 |  | 2 + 2 = 4 | true |
| 29 | p36.26.1 | 3 |  | 2 + (-2) = 0 | true |
| 30 | p36.27.4 | 3 |  | 5 + 41 + 6 = 52 | true |
| 31 | p36.29.5 | 3 |  | 41 + 6 + 5 = 52 | true |
| 32 | p36.31.6 | 3 |  | 563 + 741 = 741 + 563 | true |
| 33 | p36.33.7 | 4 |  | x := 1; x = 1; x + 1 = 2; x ≠ 105 | true (1 case) |
| 34 | p36.37.6 | 4 |  | x := 105; x ≠ 1; x + 1 = 106; x = 105 | true (1 case) |
| 35 | p36.41.5 | 4 |  | x := 561; y := x; y = 561; y + (-11) = 550; y := x + 50; y = 611 | true (1 case) |
| 36 | p37.1.5 | 3 |  | 0 × 0 = 0 | true |
| 37 | p37.3.1 | 3 |  | 1 × 0 = 0 | true |
| 38 | p37.4.4 | 3 |  | 1 × 2 = 2 | true |
| 39 | p37.5.7 | 3 |  | 2 × 2 = 4 | true |
| 40 | p37.7.3 | 3 |  | 3 × 4 = 12 | true |
| 41 | p37.8.6 | 3 |  | x × 0 = 0 | true (10 cases) |
| 42 | p37.10.2 | 3 |  | x × 2 = x + x | true (10 cases) |
| 43 | p37.12.3 | 3 |  | x × 2 = 2 × x | true (10 cases) |
| 44 | p37.14.4 | 3 |  | x × y = y × x | true (100 cases) |
| 45 | p37.16.5 | 3 |  | (x + y) × a = x × a + y × a | true (1000 cases) |
| 46 | p37.20.7 | 3 |  | x × y × a = x × a × y | true (1000 cases) |
| 47 | p37.32.3 | 3 |  | x - y = x + (-1) × y | true (100 cases) |
| 48 | p37.35.2 | 3 |  | 4 - (-5) = 9 | true |
| 49 | p37.36.5 | 3 |  | 14 - 9 = 5 | true |
| 50 | p37.38.1 | 3 |  | x - y - a = x - (y + a) | true (1000 cases) |
| 51 | p37.41.5 | 3 |  | (-67) - 71 = -138 | true |
| 52 | p37.43.1 | 3 |  | 4 / 4 = 1 | true |
| 53 | p37.44.4 | 3 |  | 4 / 2 = 2 | true |
| 54 | p37.45.7 | 3 |  | (x + y) / y = x | **false as written** (e.g. x = 1, y = 1); true with sub for div at p37.46.1, or mul for add at p37.46.3 |
| 55 | p37.48.1 | 3 |  | (x + y) / x = y | **false as written** (e.g. x = 1, y = 1); true with sub for div at p37.48.2, or mul for add at p37.48.4 |
| 56 | p38.2.2 | 3 |  | x / y / a = x / (y + a) | **false as written** (e.g. x = 1, y = 1, a = 1); true with mul for add at p38.4.5 |
| 57 | p38.5.6 | 3 |  | x / y / (a / b) = (x + b) / (y + a) | **false as written** (e.g. x = 1, y = 1, a = 1, b = 2); true with mul for every add (2 places), or add for every div (4 places), or sub for every div (4 places) |
| 58 | p38.10.6 | 3 |  | 63 / 9 = 7 | true |
| 59 | p38.12.2 | 3 |  | 125 / 25 = 5 | true |
| 60 | p38.13.5 | 3 |  | 3 / 2 = 1.5 | true |
| 61 | p38.15.3 | 3 |  | 1 / 3 = 0.333313 | true |
| 62 | p38.17.1 | 3 |  | 15 / 4 = 3.75 | true |
| 63 | p38.18.6 | 3 |  | 8 / 7 = 1.14282 | true |
| 64 | p38.20.4 | 4 |  | 1.33331 × 33 = 44 | true |
| 65 | p38.22.2 | 4 |  | 36 × 6.16669 = 222 | true |
| 66 | p38.23.7 | 4 |  | 2.33331 + 5.66663 = 24 | **false as written**: left side 131071/16384 (7.999939), right side 24; true with 10000102 for 10000002 at p38.24.3, or 10000111 for 10000011 at p38.24.7, or 10000020 for 10000120 at p38.25.5 |
| 67 | p38.25.7 | 4 |  | 7.21429 + 11.2857 = 18.5 | true |
| 68 | p38.28.2 | 3 |  | 1^x = 1 | true (10 cases) |
| 69 | p38.29.5 | 3 |  | 4^0.5 = 2 | true |
| 70 | p38.31.3 | 3 |  | 9^0.5 = 3 | true |
| 71 | p38.33.1 | 3 |  | (x × x)^0.5 = x | true for positive values only (3 of 10 cases fail, e.g. x = -1) |
| 72 | p38.35.4 | 3 |  | x^2 = x × x | true (10 cases) |
| 73 | p38.37.5 | 3 |  | x^3 = x × x × x | true (10 cases) |
| 74 | p38.40.4 | 3 |  | (x^y)^a = x^(y × a) | true for positive values only (45 of 950 cases fail, e.g. x = -1, y = 2, a = 1/2) |
| 75 | p38.44.1 | 3 |  | 3^4 = 81 | true |
| 76 | p38.45.4 | 3 |  | 4^1.5 = 8 | true |
| 77 | p38.47.2 | 3 |  | 2^0.5 = 1.41418 | true |
| 78 | p39.1.2 | 3 |  | 5^0.5 = 2.23602 | true |
| 79 | p39.3.2 | 3 |  | (-1)^0.5 = i·1 | true |
| 80 | p39.5.3 | 3 |  | (-4)^0.5 = i·2 | true |
| 81 | p39.7.4 | 3 |  | i·1 × i·1 = -1 | true |
| 82 | p39.9.6 | 3 |  | (x + i·y) × (a + i·b) = x × a - y × b + i·(y × a + x × b) | true (10000 cases) — *operator written between its operands at p39.14.3* |
| 83 | p39.18.4 | 2 |  | x^2 := 1; x = 1 or x = -1 | true (2 cases) |
| 84 | p39.21.6 | 2 |  | (x + 1) × (x + (-1)) := 0; x = 1 or x = -1 | true (2 cases) |
| 85 | p39.26.4 | 3 |  | `( x := 0 ) ( y = div ( add ( mul ( -1 , a ) , pow ( sub ( mul ( a , a ) , mul ( 10 , mul ( b , c ) ) , 0 . 2000000 ) ) ) , mul ( 2 , b ) ) ) or ( y = div ( sub ( mul ( -1 , a ) , pow ( sub ( mul ( a , a ) , mul ( 10 , mul ( b , c ) ) , 0 . 2000000 ) ) ) , mul ( 2 , b ) ) ) ( x = add ( mul ( b , mul ( y , y ) ) , add ( mul ( a , y ) , c ) ) )` | **cannot be parsed**: sub with 3 arguments at p39.29.5; true with closing bracket moved from p39.33.1 to before p39.32.2; closing bracket moved from p39.40.5 to before p39.39.6 |
| 86 | p39.46.6 | 3 |  | x^((-1) × y) = 1 / x^y | true (91 cases) |
| 87 | p40.2.3 | 3 |  | (i·1)^0.5 = 2^-0.5 + i·2^-0.5 | true |
| 88 | p40.7.5 | 3 |  | e^(i·pi) = -1 | true |
| 89 | p40.9.4 | 3 |  | e = 2.71826 | true |
| 90 | p40.10.4 | 3 |  | pi = 3.14154 | true |
| 91 | p40.11.4 | 3 |  | e^(i·(pi / 2)) = i·(-1) | **false as written**: left side 1i, right side -1i; true with 20000002 for 10000002 at p40.13.1, or 10000001 for 20000001 at p40.14.1 |
| 92 | p40.14.4 | 3 |  | e^2 = 7.38904 | true |
| 93 | p40.16.2 | 3 |  | pi^e = 22.4591 | true |
| 94 | p44.39.1 | 3 |  | alpha = 7.2973 × 10^-3 | true |
| 95 | p44.41.4 | 3 |  | alpha = 1 / 137.036 | true |
| 96 | p44.43.2 | 3 |  | mp/me = 1809.15 | **false as written**: left side 1836.153, right side 29641157/16384 (1809.153) |
| 97 | p44.44.2 | 3 |  | alpha\_G = 1.75177 × 10^-45 | true |
| 98 | p44.46.5 | 3 |  | m\_e = alpha\_G^0.5 × m\_Pl | true |
| 99 | p45.1.1 | 3 |  | m\_p = mp/me × m\_e | true |
| 100 | p45.2.4 | 3 |  | m\_p = 1809.15 × m\_e | **false as written**: left side 1.672622e-27, right side 1.648027e-27 |
| 101 | p45.4.2 | 3 |  | m\_n = 1839.68 × m\_e | **false as written**: left side 1.674927e-27, right side 1.675838e-27 |
| 102 | p45.5.7 | 3 |  | m\_n = 1.0014 × m\_p | true |
| 103 | p45.7.5 | 3 |  | m\_p = 7.68549 × 10^-20 × m\_Pl | true — *fraction word 22233133 carries the class digit of negative numbers at p45.8.7* |
| 104 | p45.10.6 | 3 |  | m\_Pl = (hbar × c / G)^0.5 | true |
| 105 | p45.13.7 | 3 |  | alpha = q\_e × q\_e / (hbar' × c × 4 × pi × eps0) | true |
| 106 | p45.18.7 | 3 |  | l\_Pl = (hbar' × G / c^3)^0.5 | true |
| 107 | p45.22.6 | 3 |  | l\_Pl = 2 × G × m\_Pl / c^2 | **false as written**: left side 1.616255e-35, right side 3.23251e-35 |
| 108 | p45.26.3 | 3 |  | q\_Pl = m\_Pl × 2 × pi × (G × eps0)^0.000305176 | **ill-typed**: the two sides have different dimensions |
| 109 | p45.30.7 | 3 |  | q\_Pl = 11.7062 × q\_e | true |
| 110 | p45.32.5 | 3 |  | E\_Pl = (hbar × c^5 / G)^0.5 | true |
| 111 | p45.36.4 | 3 |  | E\_Pl = m\_Pl × c × c | true |
| 112 | p45.38.5 | 3 |  | T\_Pl = E\_Pl / k\_B | true |
| 113 | p45.40.1 | 3 |  | P\_Pl = c^5 / G | true |
| 114 | p45.42.2 | 3 |  | t\_Pl = l\_Pl / c | true |
| 115 | p45.44.2 | 2 | Sun | mass = 9.13843 × 10^-37 × m\_Pl | agrees only after a correction: 1.9889e+30 kg; reference value 1.9884e+30 kg, ratio 1.0003; read with: sign of the exponent of ten reversed |
| 116 | p45.47.3 | 2 | Sun | temperature = 3.93713 × 10^-29 × T\_Pl | **differs**: 5578.1 K; reference value 5772 K, ratio 0.9664 |
| 117 | p46.2.4 | 2 | Sun | luminosity = 1.06 × 10^-26 × P\_Pl | agrees: 3.8459e+26 W; reference value 3.828e+26 W, ratio 1.0047 |
| 118 | p46.5.5 | 2 | Sun | radius = 4.30316 × 10^43 × l\_Pl | agrees: 6.955e+08 m; reference value 6.957e+08 m, ratio 0.99971 |
| 119 | p46.8.6 | 2 | Sun | age = 2.67499 × 10^60 × t\_Pl | agrees: 1.4422e+17 s; reference value 1.4422e+17 s, ratio 0.99998 |
| 120 | p46.11.7 | 2 | Sun | orbited-by: Mercury, Venus, Earth, Mars, Jupiter, Saturn, Uranus, Neptune | fact — *listed as a defect: Sun is said to be orbited by Mercury (31130100): no entry under this word* |
| 121 | p46.14.6 | 2 | Sun | mass = mass × (0.734497 × H-1 + 0.248474 × He-4 + 0.00769043 × O-16 + 0.00292969 × C-12 + 0.00152588 × Fe-56 + 0.00109863 × S-32 + 0.000915527 × N-14 + 0.000671387 × Si-28 + 0.00012207 × H-2 + 0.00115967 × Ne-20 + 3.25995 × 10^-5 × C-13 + 1.50751 × 10^-5 × O-18 + 2.85999 × 10^-6 × O-17 + 3.29999 × 10^-6 × N-15 + 1.20001 × 10^-4 × Ne-21 + 3.5 × 10^-6 × Ne-22 + 0.000793457) | agrees: fractions add up to 1.0001 — *digit outside 0-3 in 20000005 at p46.30.5* — *digit outside 0-3 in 20000005 at p46.33.3* — *digit outside 0-3 in 20000006 at p46.36.1* — *digit outside 0-3 in 20000006 at p46.38.6* — *digit outside 0-3 in 20000006 at p46.44.2* |
| 122 | p46.46.3 | 3 |  | x + y + a = (x + y) + a | true (1000 cases) |
| 123 | p47.1.4 | 3 |  | x + y + a + b = (x + y) + (a + b) | true (10000 cases) |
| 124 | p47.6.2 | 2 | proton | mass = m\_p | agrees: 1.6726e-27 kg; reference value 1.6726e-27 kg, ratio 1 |
| 125 | p47.6.7 | 2 | proton | charge = (-1) + q\_e | agrees only after a correction: -1.6022e-19 C; reference value -1.6022e-19 C, ratio 1; read with: 'add' read as 'mul' (1 place) |
| 126 | p47.8.3 | 2 | proton | radius = 5.41382 + 10^19 + l\_Pl | agrees only after a correction: 8.7501e-16 m; reference value 8.414e-16 m, ratio 1.0399; read with: 'add' read as 'mul' (2 places) — *the word for the imaginary unit stands where the radix point is expected at p47.9.4* |
| 127 | p47.12.3 | 2 | electron | mass = m\_e | agrees: 9.1094e-31 kg; reference value 9.1094e-31 kg, ratio 1 |
| 128 | p47.13.1 | 2 | electron | charge = q\_e | agrees: 1.6022e-19 C; reference value 1.6022e-19 C, ratio 1 |
| 129 | p47.13.6 | 2 | electron | radius = 0 | agrees: 0 m; reference value 0 m, ratio 1 |
| 130 | p47.15.3 | 2 | neutron | mass = m\_n | agrees: 1.6749e-27 kg; reference value 1.6749e-27 kg, ratio 1 |
| 131 | p47.16.1 | 2 | neutron | charge = 0 | agrees: 0 C; reference value 0 C, ratio 1 |
| 132 | p47.17.5 | 2 | H-1 | proton + electron | definition |
| 133 | p47.18.6 | 2 | H-1 | mass = 7.68152 × 10^-20 × m\_Pl | **differs**: 1.6718e-27 kg; reference value 1.6735e-27 kg, ratio 0.99898 |
| 134 | p47.21.7 | 2 | H-1 | atomic-radius = 3.27441 × 10^24 × l\_Pl | agrees: 5.2923e-11 m; reference value 5.2918e-11 m, ratio 1.0001 |
| 135 | p47.25.1 | 2 | H-1 | ionisation-energy = 1.11389 × 10^-27 × E\_Pl | agrees: 2.1789e-18 J; reference value 2.1787e-18 J, ratio 1.0001 |
| 136 | p47.28.2 | 2 | H-1 | binding-energy = 0 | agrees: 0 J; reference value 0 J, ratio 1 |
| 137 | p47.28.7 | 1 | H-1 | spectral-lines = (1.30585 × 10^34 × l\_Pl, 4.06079 × 10^28 × l\_Pl, 3.00757 × 10^28 × l\_Pl, 2.68585 × 10^28 × l\_Pl, 2.53796 × 10^28 × l\_Pl) | agrees: 0.21106 m; 6.5633e-07 m; 4.861e-07 m; 4.341e-07 m; 4.102e-07 m; reference values 0.21106 m; 6.5628e-07 m; 4.8614e-07 m; 4.3405e-07 m; 4.1017e-07 m; ratios 0.99999, 1.0001, 0.99993, 1.0001, 1.0001 |
| 138 | p47.44.1 | 2 | H-2 | proton + neutron + electron | definition |
| 139 | p47.45.4 | 2 | H-2 | `mass = mul ( mul ( 1 . 2020321 ) , pow ( 22 , -103 ) ) , m_Pl` | **cannot be parsed**: mul with 1 argument at p47.46.2; with closing bracket moved from p47.46.7 to before p47.48.4: mass = 1.53473 × 10^-19 × m\_Pl — **differs**: 3.3402e-27 kg; reference value 3.3445e-27 kg, ratio 0.99873 |
| 140 | p47.48.5 | 2 | H-2 | `binding-energy = mul ( mul ( 1 . 3102000 ) , pow ( 22 , -112 ) ) , E_Pl` | **cannot be parsed**: mul with 1 argument at p48.1.3; with closing bracket moved from p48.2.1 to before p48.3.5: binding-energy = 1.82031 × 10^-22 × E\_Pl — agrees: 3.5607e-13 J; reference value 3.5641e-13 J, ratio 0.99903 |
| 141 | p48.4.5 | 2 | He-3 | 2 × proton + neutron + 2 × electron | definition |
| 142 | p48.7.4 | 2 | He-3 | `mass = mul ( mul ( 2 . 1031011 ) , pow ( 22 , -103 ) ) , m_Pl` | **cannot be parsed**: mul with 1 argument at p48.8.2; with closing bracket moved from p48.8.7 to before p48.10.4: mass = 2.30109 × 10^-19 × m\_Pl — agrees: 5.0082e-27 kg; reference value 5.0082e-27 kg, ratio 0.99999 |
| 143 | p48.11.4 | 2 | He-4 | 2 × proton + 2 × neutron + 2 × electron | definition |
| 144 | p48.15.1 | 2 | He-4 | `mass = mul ( mul ( 3 . 0031301 ) , pow ( 22 , -103 ) ) , m_Pl` | **cannot be parsed**: mul with 1 argument at p48.15.6; with closing bracket moved from p48.16.4 to before p48.18.1: mass = 3.05377 × 10^-19 × m\_Pl — agrees: 6.6463e-27 kg; reference value 6.6465e-27 kg, ratio 0.99998 |
| 145 | p48.19.1 | 2 | C-12 | 6 × proton + 6 × neutron + 6 × electron | definition |
| 146 | p48.22.5 | 2 | C-12 | mass = 9.15552 × 10^-19 × m\_Pl | agrees: 1.9926e-26 kg; reference value 1.9926e-26 kg, ratio 1 |
| 147 | p48.25.6 | 2 | C-12 | binding-energy = 7.54871 × 10^-21 × E\_Pl | agrees: 1.4766e-11 J; reference value 1.4766e-11 J, ratio 1 |
| 148 | p48.29.6 | 2 | C-13 | 6 × proton + 7 × neutron + 6 × electron | definition |
| 149 | p48.33.3 | 2 | C-13 | mass = 9.92108 × 10^-19 × m\_Pl | agrees: 2.1593e-26 kg; reference value 2.1593e-26 kg, ratio 1 |
| 150 | p48.37.3 | 2 | N-14 | 7 × proton + 7 × neutron + 7 × electron | definition |
| 151 | p48.40.7 | 2 | N-14 | mass = 1.06836 × 10^-18 × m\_Pl | agrees: 2.3252e-26 kg; reference value 2.3253e-26 kg, ratio 0.99998 |
| 152 | p48.44.7 | 2 | N-15 | 7 × proton + 8 × neutron + 7 × electron | definition |
| 153 | p48.48.4 | 2 | N-15 | mass = 1.14447 × 10^-18 × m\_Pl | agrees: 2.4909e-26 kg; reference value 2.4908e-26 kg, ratio 1 |
| 154 | p49.4.4 | 2 | O-16 | 8 × proton + 8 × neutron + 8 × electron | definition |
| 155 | p49.8.1 | 2 | O-16 | mass = 1.22034 × 10^-18 × m\_Pl | agrees: 2.656e-26 kg; reference value 2.656e-26 kg, ratio 0.99999 |
| 156 | p49.12.1 | 2 | O-17 | 8 × proton + 9 × neutron + 8 × electron | definition |
| 157 | p49.15.5 | 2 | O-17 | mass = 1.46893 × 10^-18 × m\_Pl | **differs**: 3.197e-26 kg; reference value 2.8228e-26 kg, ratio 1.1326 |
| 158 | p49.19.5 | 2 | O-18 | 8 × proton + 10 × neutron + 8 × electron | definition |
| 159 | p49.23.2 | 2 | O-18 | mass = 1.37329 × 10^-18 × m\_Pl | agrees: 2.9889e-26 kg; reference value 2.9888e-26 kg, ratio 1 |
| 160 | p49.27.2 | 2 | Ne-20 | 10 × proton + 10 × neutron + 10 × electron | definition |
| 161 | p49.30.6 | 2 | Ne-20 | mass = 1.52539 × 10^-18 × m\_Pl | agrees: 3.3199e-26 kg; reference value 3.3198e-26 kg, ratio 1 |
| 162 | p49.34.6 | 2 | Ne-21 | 10 × proton + 11 × neutron + 10 × electron | definition |
| 163 | p49.38.3 | 2 | Ne-21 | mass = 1.60175 × 10^-18 × m\_Pl | agrees: 3.4861e-26 kg; reference value 3.4861e-26 kg, ratio 1 |
| 164 | p49.42.3 | 2 | Ne-22 | 10 × proton + 12 × neutron + 10 × electron | definition |
| 165 | p49.45.7 | 2 | Ne-22 | mass = 1.67786 × 10^-18 × m\_Pl | agrees: 3.6517e-26 kg; reference value 3.6518e-26 kg, ratio 1 |
| 166 | p50.1.7 | 2 | Na-23 | 10 × proton + 13 × neutron + 10 × electron | definition — *listed as a defect: Na-23: written as 10 protons, 13 neutrons, 10 electrons; mass 22.99049 u; the mass is that of Na-23* |
| 167 | p50.5.4 | 2 | Na-23 | mass = 1.75409 × 10^-18 × m\_Pl | agrees: 3.8177e-26 kg; reference value 3.8175e-26 kg, ratio 1 |
| 168 | p50.9.4 | 2 | Mg-24 | 12 × proton + 12 × neutron + 12 × electron | definition |
| 169 | p50.13.1 | 2 | Mg-24 | mass = 1.82996 × 10^-18 × m\_Pl | agrees: 3.9828e-26 kg; reference value 3.9828e-26 kg, ratio 0.99999 |
| 170 | p50.17.1 | 2 | Si-28 | 14 × proton + 14 × neutron + 14 × electron | definition |
| 171 | p50.20.5 | 2 | Si-28 | mass = 2.13452 × 10^-18 × m\_Pl | agrees: 4.6456e-26 kg; reference value 4.6457e-26 kg, ratio 0.99999 |
| 172 | p50.24.5 | 2 | S-32 | 16 × proton + 16 × neutron + 16 × electron | definition |
| 173 | p50.28.2 | 2 | S-32 | mass = 2.43933 × 10^-18 × m\_Pl | agrees: 5.309e-26 kg; reference value 5.3091e-26 kg, ratio 0.99999 |
| 174 | p50.32.2 | 2 | Ar-40 | 18 × proton + 22 × neutron + 18 × electron | definition |
| 175 | p50.35.6 | 2 | Ar-40 | mass = 3.04895 × 10^-18 × m\_Pl | agrees: 6.6358e-26 kg; reference value 6.6359e-26 kg, ratio 0.99999 |
| 176 | p50.39.6 | 2 | Fe-56 | 26 × proton + 30 × neutron + 26 × electron | definition |
| 177 | p50.43.3 | 2 | Fe-56 | mass = 4.26764 × 10^-18 × m\_Pl | agrees: 9.2882e-26 kg; reference value 9.2882e-26 kg, ratio 1 — *1 closing bracket supplied at the end of the line at p50.46.1* |
| 178 | p50.46.6 | 2 | H2 | 2 × (H-1 or H-2) | definition |
| 179 | p51.1.3 | 2 | H2O | 2 × (H-1 or H-2) + (O-16 or O-17 or O-18) | definition |
| 180 | p51.5.4 | 2 | O2 | 2 × (O-16 or O-17 or O-18) | definition |
| 181 | p51.8.3 | 2 | O3 | 3 × (O-16 or O-17 or O-18) | definition |
| 182 | p51.11.2 | 2 | N2 | 2 × (N-14 or N-15) | definition |
| 183 | p51.13.6 | 2 | NO | (N-14 or N-15) + (O-16 or O-17 or O-18) | definition |
| 184 | p51.17.2 | 2 | CO | (C-12 or C-13) + (O-16 or O-17 or O-18) | definition |
| 185 | p51.20.5 | 2 | CO2 | (C-12 or C-13) + 2 × (O-16 or O-17 or O-18) | definition |
| 186 | p51.24.6 | 2 | SO2 | S-32 + 2 × (O-16 or O-17 or O-18) | definition |
| 187 | p51.28.3 | 2 | NH3 | (N-14 or N-15) + 3 × (H-1 or H-2) | definition |
| 188 | p51.32.2 | 2 | CH4 | (C-12 or C-13) + 4 × (H-1 or H-2) | definition |
| 189 | p51.36.1 | 2 | C2H6 | 2 × (C-12 or C-13) + 6 × (H-1 or H-2) | definition |
| 190 | p51.40.5 | 2 | NH4SH | (N-14 or N-15) + S-32 + 5 × (H-1 or H-2) | definition |
| 191 | p57.26.1 | 2 | Mercury\* | mass = 1.51727 + 10^31 + m\_Pl | agrees only after a correction: 3.3022e+23 kg; reference value 3.301e+23 kg, ratio 1.0004; read with: 'add' read as 'mul' (2 places) |
| 192 | p57.29.2 | 2 | Mercury\* | temperature ≤ 4.94073 + 10^-30 + T\_Pl | agrees only after a correction: 700 K; reference typical value 440 K, ratio 1.5909; read with: 'add' read as 'mul' (2 places) |
| 193 | p57.32.3 | 2 | Mercury\* | temperature ≥ 5.64661 + 10^-31 + T\_Pl | agrees only after a correction: 80 K; reference typical value 440 K, ratio 0.18182; read with: 'add' read as 'mul' (2 places) |
| 194 | p57.35.4 | 2 | Mercury\* | radius = 1.50946 + 10^41 + l\_Pl | agrees only after a correction: 2.4397e+06 m; reference value 2.4397e+06 m, ratio 0.99999; read with: 'add' read as 'mul' (2 places) |
| 195 | p57.38.5 | 2 | Mercury\* | semi-major-axis = 3.58295 + 10^-35 + l\_Pl | **differs**: 5.791e-70 m; reference value 5.7909e+10 m, ratio 1e-80; read with: 'add' read as 'mul' (2 places) |
| 196 | p57.41.6 | 2 | Mercury\* | eccentricity = 0.205627 | agrees: 0.20563; reference value 0.2056, ratio 1.0001 |
| 197 | p57.42.6 | 2 | Mercury\* | orbital-period = 1.40979 + 10^-50 + T\_Pl | agrees only after a correction: 7.6005e+06 s; reference value 7.6005e+06 s, ratio 1; read with: 'add' read as 'mul' (2 places); sign of the exponent of ten reversed; T\_Pl read as t\_Pl |
| 198 | p57.45.7 | 2 | Mercury\* | rotation-period = 9.39862 + 10^-49 + T\_Pl | agrees only after a correction: 5.067e+06 s; reference value 5.0674e+06 s, ratio 0.99993; read with: 'add' read as 'mul' (2 places); sign of the exponent of ten reversed; T\_Pl read as t\_Pl |
| 199 | p58.1.1 | 2 | Mercury\* | orbits: Sun | fact |
| 200 | p58.2.4 | 2 | Mercury\* / atmosphere | mass = 9.21002 + 10^10 + m\_Pl | agrees only after a correction: 2004.5 kg; reference upper limit 10000 kg, ratio 0.20045; read with: 'add' read as 'mul' (2 places) |
| 201 | p58.5.5 | 2 | Mercury\* / atmosphere | mass = mass + 0.419983 + O2 + 0.289978 + Na-23 + 0.219971 + H2 + 0.0599976 + He-4 + 0.0100098 | agrees only after a correction: fractions add up to 0.9999; read with: 'add' read as 'mul' (5 places) |
| 202 | p58.14.1 | 2 | Venus | mass = 2.23712 + 10^32 + m\_Pl | agrees only after a correction: 4.8689e+24 kg; reference value 4.8673e+24 kg, ratio 1.0003; read with: 'add' read as 'mul' (2 places) |
| 203 | p58.17.2 | 2 | Venus | temperature = 5.18781 + 10^-30 + T\_Pl | agrees only after a correction: 735 K; reference value 737 K, ratio 0.99729; read with: 'add' read as 'mul' (2 places) |
| 204 | p58.20.3 | 2 | Venus | radius = 3.74432 + 10^-41 + l\_Pl | agrees only after a correction: 6.0518e+06 m; reference value 6.0518e+06 m, ratio 1; read with: 'add' read as 'mul' (2 places); sign of the exponent of ten reversed |
| 205 | p58.23.4 | 2 | Venus | semi-major-axis = 6.69507 + 10^-45 + l\_Pl | agrees only after a correction: 1.0821e+11 m; reference value 1.0821e+11 m, ratio 0.99999; read with: 'add' read as 'mul' (2 places); sign of the exponent of ten reversed |
| 206 | p58.26.5 | 2 | Venus | eccentricity = 0.0067749 | agrees: 0.0067749; reference value 0.0068, ratio 0.99631 |
| 207 | p58.27.5 | 2 | Venus | orbital-period = 3.10107 + 10^50 + T\_Pl | **differs**: 1.6719e+07 s; reference value 1.9414e+07 s, ratio 0.86116; read with: 'add' read as 'mul' (2 places); T\_Pl read as t\_Pl |
| 208 | p58.30.6 | 2 | Venus | rotation-period = 3.89459 + 10^50 + T\_Pl | agrees only after a correction: 2.0997e+07 s; reference value 2.0997e+07 s, ratio 0.99997; read with: 'add' read as 'mul' (2 places); T\_Pl read as t\_Pl |
| 209 | p58.33.7 | 2 | Venus | orbits: Sun | fact |
| 210 | p58.35.3 | 2 | Venus / atmosphere | mass = 2.20538 + 10^28 + m\_Pl | agrees only after a correction: 4.7999e+20 kg; reference value 4.8e+20 kg, ratio 0.99997; read with: 'add' read as 'mul' (2 places) |
| 211 | p58.38.4 | 2 | Venus / atmosphere | mass = mass + 0.965027 + CO2 + 0.0349731 + N2 + 1.5 + 10^-4 + SO2 + 7 + 10^-5 + Ar-40 + 1.70001 + 10^-5 + CO + 1.20001 + 10^-5 + He-4 + 7 + 10^-6 + Ne-20 | agrees only after a correction: fractions add up to 1.0003; read with: 'add' read as 'mul' (13 places) |
| 212 | p59.8.6 | 2 | Earth | mass = 2.74493 + 10^32 + m\_Pl | agrees only after a correction: 5.9742e+24 kg; reference value 5.9722e+24 kg, ratio 1.0003; read with: 'add' read as 'mul' (2 places) |
| 213 | p59.11.7 | 2 | Earth | temperature ≤ 2.3363 + 10^-30 + T\_Pl | agrees only after a correction: 331 K; reference typical value 288 K, ratio 1.1493; read with: 'add' read as 'mul' (2 places) |
| 214 | p59.15.1 | 2 | Earth | temperature ≥ 1.29871 + 10^-30 + T\_Pl | agrees only after a correction: 184 K; reference typical value 288 K, ratio 0.63888; read with: 'add' read as 'mul' (2 places) |
| 215 | p59.18.2 | 2 | Earth | radius ≤ 3.94623 + 10^44 + l\_Pl | **differs**: 6.3781e+09 m; reference bound 6.3781e+06 m, ratio 1000; read with: 'add' read as 'mul' (2 places) |
| 216 | p59.21.3 | 2 | Earth | radius ≥ 3.93304 + 10^44 + l\_Pl | **differs**: 6.3568e+09 m; reference bound 6.3568e+06 m, ratio 1000; read with: 'add' read as 'mul' (2 places) |
| 217 | p59.24.4 | 2 | Earth | semi-major-axis = 9.25586 + 10^45 + l\_Pl | agrees only after a correction: 1.496e+11 m; reference value 1.496e+11 m, ratio 1; read with: 'add' read as 'mul' (2 places) |
| 218 | p59.27.5 | 2 | Earth | eccentricity = 0.0167236 | agrees: 0.016724; reference value 0.0167, ratio 1.0014 |
| 219 | p59.28.5 | 2 | Earth | orbital-period = 5.85358 + 10^50 + T\_Pl | agrees only after a correction: 3.1558e+07 s; reference value 3.1558e+07 s, ratio 1; read with: 'add' read as 'mul' (2 places); T\_Pl read as t\_Pl |
| 220 | p59.31.6 | 2 | Earth | rotation-period = 1.59821 + 10^48 + T\_Pl | agrees only after a correction: 86163 s; reference value 86164 s, ratio 0.99999; read with: 'add' read as 'mul' (2 places); T\_Pl read as t\_Pl |
| 221 | p59.34.7 | 2 | Earth | orbits: Sun | fact |
| 222 | p59.35.6 | 2 | Earth | orbited-by: Moon | fact |
| 223 | p59.36.5 | 2 | Earth | mass = mass + 0.294556 + Fe-56 + 0.299988 + O-16 + 0.139954 + Si-28 + 0.109985 + Mg-24 + 0.0280151 + S-32 + 0.146973 | **differs**: fractions add up to 1.0195; read with: 'add' read as 'mul' (6 places) |
| 224 | p59.45.6 | 2 | Earth / atmosphere | mass ≤ 5.14728 + 10^18 + m\_Pl | agrees only after a correction: 5.1473e+18 kg; reference typical value 5.1e+18 kg, ratio 1.0093; read with: 'add' read as 'mul' (2 places); figure taken as SI units, not as a multiple of m\_Pl |
| 225 | p59.48.7 | 2 | Earth / atmosphere | mass ≥ 5.14874 + 10^18 + m\_Pl | agrees only after a correction: 5.1487e+18 kg; reference typical value 5.1e+18 kg, ratio 1.0096; read with: 'add' read as 'mul' (2 places); figure taken as SI units, not as a multiple of m\_Pl |
| 226 | p60.4.1 | 2 | Earth / atmosphere | mass = mass + 0.52771 + N2 + 0.208496 + O2 + 0.00897217 + Ar-40 + 0.00396729 + H2O + at least 3.83002 + 10^-4 + CO2 + 1.81097 + 10^-5 + Ne-20 + 5.21997 + 10^-6 + He-4 + at least 1.745 + 10^-6 + CH4 + 3.5 + 10^-8 + O3 | **differs**: fractions add up to 0.7496; read with: 'add' read as 'mul' (15 places) — *relation word used as a prefix (at least / at most) at p60.11.1* — *relation word used as a prefix (at least / at most) at p60.19.3* |
| 227 | p60.24.7 | 2 | Earth | flag-1 | stated, without a value |
| 228 | p60.25.3 | 2 | Earth | flag-2 | stated, without a value |
| 229 | p60.26.5 | 2 | Moon | mass = 3.37604 + 10^30 + m\_Pl | agrees only after a correction: 7.3477e+22 kg; reference value 7.346e+22 kg, ratio 1.0002; read with: 'add' read as 'mul' (2 places) |
| 230 | p60.29.6 | 2 | Moon | temperature ≤ 2.75275 + 10^30 + T\_Pl | agrees only after a correction: 390 K; reference bound 390 K, ratio 1; read with: 'add' read as 'mul' (2 places); sign of the exponent of ten reversed |
| 231 | p60.32.7 | 2 | Moon | temperature ≥ 4.94073 + 10^-31 + T\_Pl | agrees only after a correction: 70 K; reference typical value 270.4 K, ratio 0.25887; read with: 'add' read as 'mul' (2 places) |
| 232 | p60.36.1 | 2 | Moon | radius ≥ 1.0741 + 10^41 + l\_Pl | agrees only after a correction: 1.736e+06 m; reference bound 1.736e+06 m, ratio 1; read with: 'add' read as 'mul' (2 places) |
| 233 | p60.39.2 | 2 | Moon | radius ≤ 1.07544 + 10^41 + l\_Pl | agrees only after a correction: 1.7382e+06 m; reference bound 1.7381e+06 m, ratio 1; read with: 'add' read as 'mul' (2 places) |
| 234 | p60.42.3 | 2 | Moon | semi-major-axis = 2.3783 + 10^43 + l\_Pl | agrees only after a correction: 3.8439e+08 m; reference value 3.844e+08 m, ratio 0.99998; read with: 'add' read as 'mul' (2 places) |
| 235 | p60.45.4 | 2 | Moon | eccentricity = 0.0548706 | agrees: 0.054871; reference value 0.0549, ratio 0.99946 |
| 236 | p60.46.4 | 2 | Moon | orbital-period = 4.3786 + 10^49 + T\_Pl | agrees only after a correction: 2.3606e+06 s; reference value 2.3606e+06 s, ratio 1; read with: 'add' read as 'mul' (2 places); T\_Pl read as t\_Pl |
| 237 | p61.1.5 | 2 | Moon | rotation-period = 4.3786 + 10^49 + T\_Pl | agrees only after a correction: 2.3606e+06 s; reference value 2.3606e+06 s, ratio 1; read with: 'add' read as 'mul' (2 places); T\_Pl read as t\_Pl |
| 238 | p61.4.6 | 2 | Moon | orbits: Earth | fact |
| 239 | p61.6.2 | 2 | Moon / atmosphere | mass = 3.26599 + 10^11 + m\_Pl | **differs**: 7108.2 kg; reference value 25000 kg, ratio 0.28433; read with: 'add' read as 'mul' (2 places) |
| 240 | p61.10.4 | 2 | Mars | mass = 2.94934 + 10^31 + m\_Pl | agrees only after a correction: 6.419e+23 kg; reference value 6.4169e+23 kg, ratio 1.0003; read with: 'add' read as 'mul' (2 places) |
| 241 | p61.13.5 | 2 | Mars | temperature ≤ 1.8916 + 10^-30 + T\_Pl | agrees only after a correction: 268 K; reference typical value 214 K, ratio 1.2523; read with: 'add' read as 'mul' (2 places) |
| 242 | p61.16.6 | 2 | Mars | temperature ≥ 1.31281 + 10^-30 + T\_Pl | agrees only after a correction: 186 K; reference typical value 214 K, ratio 0.86914; read with: 'add' read as 'mul' (2 places) |
| 243 | p61.19.7 | 2 | Mars | radius ≤ 2.10126 + 10^41 + l\_Pl | agrees only after a correction: 3.3962e+06 m; reference bound 3.3962e+06 m, ratio 0.99999; read with: 'add' read as 'mul' (2 places) |
| 244 | p61.23.1 | 2 | Mars | radius ≥ 2.08893 + 10^41 + l\_Pl | agrees only after a correction: 3.3762e+06 m; reference bound 3.3762e+06 m, ratio 1; read with: 'add' read as 'mul' (2 places) |
| 245 | p61.26.2 | 2 | Mars | semi-major-axis = 1.41028 + 10^46 + l\_Pl | agrees only after a correction: 2.2794e+11 m; reference value 2.2796e+11 m, ratio 0.99992; read with: 'add' read as 'mul' (2 places) |
| 246 | p61.29.3 | 2 | Mars | eccentricity = 0.0933838 | agrees: 0.093384; reference value 0.0935, ratio 0.99876 |
| 247 | p61.30.3 | 2 | Mars | orbital-period = 1.10095 + 10^51 + T\_Pl | agrees only after a correction: 5.9355e+07 s; reference value 5.9355e+07 s, ratio 1; read with: 'add' read as 'mul' (2 places); T\_Pl read as t\_Pl |
| 248 | p61.33.4 | 2 | Mars | rotation-period = 1.64423 + 10^48 + T\_Pl | agrees only after a correction: 88644 s; reference value 88642 s, ratio 1; read with: 'add' read as 'mul' (2 places); T\_Pl read as t\_Pl |
| 249 | p61.36.5 | 2 | Mars | orbits: Sun | fact |
| 250 | p61.38.1 | 2 | Mars / atmosphere | mass = 1.14868 + 10^24 + m\_Pl | agrees only after a correction: 2.5e+16 kg; reference value 2.5e+16 kg, ratio 1; read with: 'add' read as 'mul' (2 places) |
| 251 | p61.41.2 | 2 | Mars / atmosphere | mass = mass + 0.953186 + CO2 + 0.0160522 + N2 + 0.0159912 + Ar-40 + 0.00128174 + O2 + 0.000671387 + CO + 0.000305176 + H2O + 1.29999 + 10^-4 + NO + 2.5 + 10^-6 + Ne-20 | **differs**: fractions add up to 0.9876; read with: 'add' read as 'mul' (11 places) |
| 252 | p62.9.1 | 2 | Jupiter | mass = 8.72388 + 10^34 + m\_Pl | agrees only after a correction: 1.8987e+27 kg; reference value 1.8981e+27 kg, ratio 1.0003; read with: 'add' read as 'mul' (2 places) |
| 253 | p62.12.2 | 2 | Jupiter | temperature = 1.16461 + 10^-30 + T\_Pl | agrees only after a correction: 165 K; reference value 165 K, ratio 1; read with: 'add' read as 'mul' (2 places) |
| 254 | p62.15.3 | 2 | Jupiter | radius ≤ 4.42334 + 10^42 + l\_Pl | agrees only after a correction: 7.1492e+07 m; reference bound 7.1492e+07 m, ratio 1; read with: 'add' read as 'mul' (2 places) |
| 255 | p62.18.4 | 2 | Jupiter | radius ≥ 4.13635 + 10^42 + l\_Pl | agrees only after a correction: 6.6854e+07 m; reference bound 6.6854e+07 m, ratio 1; read with: 'add' read as 'mul' (2 places) |
| 256 | p62.21.5 | 2 | Jupiter | semi-major-axis = 4.81702 + 10^46 + l\_Pl | agrees only after a correction: 7.7855e+11 m; reference value 7.7848e+11 m, ratio 1.0001; read with: 'add' read as 'mul' (2 places) |
| 257 | p62.24.6 | 2 | Jupiter | eccentricity = 0.0484009 | agrees: 0.048401; reference value 0.0487, ratio 0.99386 |
| 258 | p62.25.6 | 2 | Jupiter | orbital-period = 6.94177 + 10^51 + T\_Pl | agrees only after a correction: 3.7425e+08 s; reference value 3.7434e+08 s, ratio 0.99977; read with: 'add' read as 'mul' (2 places); T\_Pl read as t\_Pl |
| 259 | p62.28.7 | 2 | Jupiter | rotation-period = 6.62744 + 10^47 + T\_Pl | agrees only after a correction: 35730 s; reference value 35730 s, ratio 1; read with: 'add' read as 'mul' (2 places); T\_Pl read as t\_Pl |
| 260 | p62.32.1 | 2 | Jupiter | orbits: Sun | fact |
| 261 | p62.32.7 | 2 | Jupiter | mass = mass + 0.710266 + H2 + 0.23999 + He-4 + 0.0499878 | agrees only after a correction: fractions add up to 1.0002; read with: 'add' read as 'mul' (3 places) |
| 262 | p62.38.4 | 2 | Saturn | mass = 2.61212 + 10^34 + m\_Pl | agrees only after a correction: 5.6851e+26 kg; reference value 5.6832e+26 kg, ratio 1.0003; read with: 'add' read as 'mul' (2 places) |
| 263 | p62.41.5 | 2 | Saturn | temperature = 9.45801 + 10^-31 + T\_Pl | agrees only after a correction: 134 K; reference value 134 K, ratio 1; read with: 'add' read as 'mul' (2 places) |
| 264 | p62.44.6 | 2 | Saturn | radius ≤ 3.72888 + 10^42 + l\_Pl | agrees only after a correction: 6.0268e+07 m; reference bound 6.0268e+07 m, ratio 1; read with: 'add' read as 'mul' (2 places) |
| 265 | p62.47.7 | 2 | Saturn | radius ≥ 3.36359 + 10^42 + l\_Pl | agrees only after a correction: 5.4364e+07 m; reference bound 5.4364e+07 m, ratio 1; read with: 'add' read as 'mul' (2 places) |
| 266 | p63.3.1 | 2 | Saturn | semi-major-axis = 8.86896 + 10^46 + l\_Pl | agrees only after a correction: 1.4334e+12 m; reference value 1.432e+12 m, ratio 1.001; read with: 'add' read as 'mul' (2 places) |
| 267 | p63.6.2 | 2 | Saturn | eccentricity = 0.&lt;name&gt; | **unreadable**: a number has no fraction digits — *a name stands where the fraction digits are expected at p63.6.7* |
| 268 | p63.7.2 | 2 | Saturn | orbital-period = 1.73596 + 10^52 + T\_Pl | agrees only after a correction: 9.359e+08 s; reference value 9.2929e+08 s, ratio 1.0071; read with: 'add' read as 'mul' (2 places); T\_Pl read as t\_Pl |
| 269 | p63.10.3 | 2 | Saturn | rotation-period = 7.11554 + 10^47 + T\_Pl | agrees only after a correction: 38362 s; reference value 38362 s, ratio 1; read with: 'add' read as 'mul' (2 places); T\_Pl read as t\_Pl |
| 270 | p63.13.4 | 2 | Saturn | orbits: Sun | fact |
| 271 | p63.15.2 | 2 | Uranus | mass = 3.99042 + 2^33 + m\_Pl | **differs**: 746.03 kg; reference value 8.6811e+25 kg, ratio 8.5937e-24; read with: 'add' read as 'mul' (2 places) |
| 272 | p63.18.3 | 2 | Uranus | temperature = 5.36426 + 10^-31 + T\_Pl | agrees only after a correction: 76 K; reference value 76 K, ratio 1; read with: 'add' read as 'mul' (2 places) |
| 273 | p63.21.4 | 2 | Uranus | radius ≤ 1.58136 + 10^42 + l\_Pl | agrees only after a correction: 2.5559e+07 m; reference bound 2.5559e+07 m, ratio 0.99999; read with: 'add' read as 'mul' (2 places) |
| 274 | p63.24.5 | 2 | Uranus | radius ≥ 1.5451 + 10^42 + l\_Pl | agrees only after a correction: 2.4973e+07 m; reference bound 2.4973e+07 m, ratio 0.99999; read with: 'add' read as 'mul' (2 places) |
| 275 | p63.27.6 | 2 | Uranus | semi-major-axis = 1.77985 + 10^47 + l\_Pl | agrees only after a correction: 2.8767e+12 m; reference value 2.867e+12 m, ratio 1.0034; read with: 'add' read as 'mul' (2 places) |
| 276 | p63.30.7 | 2 | Uranus | eccentricity = 0.0471802 | agrees: 0.04718; reference value 0.0469, ratio 1.006 |
| 277 | p63.31.7 | 2 | Uranus | orbital-period = 4.93585 + 10^52 + T\_Pl | agrees only after a correction: 2.661e+09 s; reference value 2.6512e+09 s, ratio 1.0037; read with: 'add' read as 'mul' (2 places); T\_Pl read as t\_Pl |
| 278 | p63.35.1 | 2 | Uranus | rotation-period = 1.15118 + 10^48 + T\_Pl | agrees only after a correction: 62063 s; reference value 62064 s, ratio 0.99999; read with: 'add' read as 'mul' (2 places); T\_Pl read as t\_Pl |
| 279 | p63.38.2 | 2 | Uranus | orbits: Sun | fact |
| 280 | p63.39.7 | 2 | Neptune | mass = 4.70679 + 10^33 + m\_Pl | agrees only after a correction: 1.0244e+26 kg; reference value 1.0241e+26 kg, ratio 1.0003; read with: 'add' read as 'mul' (2 places) |
| 281 | p63.43.1 | 2 | Neptune | temperature = 5.08191 + 10^-31 + T\_Pl | agrees only after a correction: 72 K; reference value 72 K, ratio 1; read with: 'add' read as 'mul' (2 places) |
| 282 | p63.46.2 | 2 | Neptune | radius ≤ 1.53217 + 10^42 + l\_Pl | agrees only after a correction: 2.4764e+07 m; reference bound 2.4764e+07 m, ratio 0.99999; read with: 'add' read as 'mul' (2 places) |
| 283 | p64.1.3 | 2 | Neptune | radius ≥ 1.50604 + 10^42 + l\_Pl | agrees only after a correction: 2.4341e+07 m; reference bound 2.4341e+07 m, ratio 1; read with: 'add' read as 'mul' (2 places) |
| 284 | p64.4.4 | 2 | Neptune | semi-major-axis = 2.78638 + 10^47 + l\_Pl | agrees only after a correction: 4.5035e+12 m; reference value 4.515e+12 m, ratio 0.99746; read with: 'add' read as 'mul' (2 places) |
| 285 | p64.7.5 | 2 | Neptune | eccentricity = 0.00860596 | agrees: 0.008606; reference value 0.0097, ratio 0.88721 |
| 286 | p64.8.5 | 2 | Neptune | orbital-period = 9.64606 + 10^52 + T\_Pl | agrees only after a correction: 5.2004e+09 s; reference value 5.2003e+09 s, ratio 1; read with: 'add' read as 'mul' (2 places); T\_Pl read as t\_Pl |
| 287 | p64.11.6 | 2 | Neptune | rotation-period = 1.07581 + 10^48 + T\_Pl | agrees only after a correction: 57999 s; reference value 57996 s, ratio 1.0001; read with: 'add' read as 'mul' (2 places); T\_Pl read as t\_Pl |
| 288 | p64.14.7 | 2 | Neptune | orbits: Sun | fact |
| 289 | p67.8.3 | 1 | H-1 | spectral-lines = (1.30585 × 10^34 × l\_Pl, 1.06079 × 10^28 × l\_Pl, 3.00757 × 10^28 × l\_Pl, 2.68585 × 10^28 × l\_Pl, 2.53796 × 10^28 × l\_Pl) | **differs**: 0.21106 m; 1.7145e-07 m; 4.861e-07 m; 4.341e-07 m; 4.102e-07 m; reference values 0.21106 m; 6.5628e-07 m; 4.8614e-07 m; 4.3405e-07 m; 4.1017e-07 m; ratios 0.99999, 0.26125, 0.99993, 1.0001, 1.0001 |

</details>
<!-- solutions:end -->

## Related work

The same method was first applied to the "extraterrestrial" practice messages that
L. D. Callimahos and H. H. Campaigne published in the *NSA Technical Journal* (1966–1969):
[nsa-extraterrestrial-messages](https://github.com/electr0sm0g/nsa-extraterrestrial-messages).
That repository also lists other messages of the same kind.

## Sources

- M. W. Busch and R. M. Reddick, "Testing SETI Message Designs",
  [arXiv:0911.3976](https://arxiv.org/abs/0911.3976) (2009). The arXiv record says the
  paper appeared in *Communication with Extraterrestrial Intelligence*, ed. D. A. Vakoch
  (2011).
- Reference values: CODATA 2018 (fundamental constants), the Atomic Mass Evaluation 2020,
  the NIST Atomic Spectra Database, and the
  [NASA planetary fact sheets](https://nssdc.gsfc.nasa.gov/planetary/factsheet/), read in
  December 2026.

## Rights

The message is the work of the authors of the paper, which is on arXiv under arXiv's
non-exclusive distribution licence. Neither the PDF, nor the file of digits, nor their
decoded text is redistributed here. The digits are written on the reader's own
computer by `python -m brdecode extract`; see [data/README.md](data/README.md). The
report in `results/` and the section above quote each statement of the message once, as
the programs read it, because that is what is checked.

## Author and contact

Etienne Lacoche, <etienne.lacoche@pm.me>

Questions, corrections and earlier sources we missed are welcome, by e-mail or as an issue.

## License

Code and documentation: [MIT](LICENSE). Copyright (c) 2026 Etienne Lacoche.
