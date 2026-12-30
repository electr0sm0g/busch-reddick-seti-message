"""What the authors of the Busch-Reddick message published about it, kept apart
from everything that was worked out from the digits.

Busch and Reddick (arXiv:0911.3976) printed three supplements:

1. "Test Message, Decoded" (PDF pages 9-34): the message in ordinary notation;
2. "Key for Encoding the Test Message" (PDF page 35);
3. "Test Message, Encoded" (PDF pages 36-78): the digits (``data/``).

This module holds a transcription of the key (2) and, for each defect that
`brdecode.check` finds in the digits (3), what the decoded text (1) has in the
same place. Nothing in `brdecode.language`, `brdecode.blind` or in
the verdicts of `brdecode.check` depends on this module: it was written after
they were finished, and it is used for comparison only.

The decoded text and the digits are not two views of one object. The text has
five copies of the first block of statements where the digits have six; two
statements of the text (a second formula for the Planck time, the composition
of Neptune) are not in the digits; the three copies of the block of constants
are identical in the digits and differ in the text. Each can therefore be wrong where the other is right, and ORIGIN
records which:

    "encoding"  the decoded text is right, or different; the defect was made
                when the text was turned into digits
    "text"      the decoded text has the same defect
    "both"      the decoded text has one defect and the digits add another
    "design"    the form is the authors' intention, as their text shows

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
from collections import OrderedDict

# ----------------------------------------------------------------------------
# Supplementary Material 2, in the order of the paper: word -> the authors' symbol
# ----------------------------------------------------------------------------
KEY = OrderedDict([
    ("00000000", "("), ("00010000", ")"), ("00020000", ","),
    ("01000001", "="), ("01000100", "not equal"), ("01001001", ">="), ("01001010", "<="),
    ("01111110", "<= (arrow: is given the value)"), ("01222210", "||"),
    ("01001000", "+"), ("01010000", "*"), ("01100000", "-"), ("01000002", "^"), ("01000200", "/"),
    ("01020000", "."), ("01000030", "i"),
    ("31000001", "e"), ("31000002", "pi"), ("31002000", "alpha"), ("31002001", "mu"), ("31002002", "alpha_g"),
    ("31002003", "m_e"), ("31002010", "m_p"), ("31002011", "m_n"), ("31002012", "m_pl"), ("31002013", "h"),
    ("31002020", "c"), ("31002021", "G"), ("31002022", "q"), ("31002023", "h_b"), ("31002030", "e_0"),
    ("31002031", "l_pl"), ("31002032", "q_pl"), ("31002033", "e_pl"), ("31002100", "T_pl"), ("31002101", "k"),
    ("31002102", "P_pl"), ("31002103", "t_pl"),
    ("31003001", "proton"), ("31003002", "neutron"), ("31003003", "electron"),
    ("31003010", "m"), ("31003011", "charge"), ("31003012", "r"), ("31003013", "r_ground"),
    ("31003020", "e_binding"), ("31003021", "n_binding"), ("31003022", "Lines"), ("31003023", "T"),
    ("31003030", "P"), ("31003031", "age"), ("31003032", "Orbited_by"), ("31003033", "semimaj_a"),
    ("31003100", "ecc"), ("31003101", "year"), ("31003102", "day"), ("31003103", "Orbits"),
    ("31003110", "atmosphere"), ("31003111", "Life"), ("31003112", "Humanity"),
    ("31020000", "1_H"), ("31020001", "2_H"), ("31020002", "3_He"), ("31020003", "4_He"), ("31020010", "12_C"),
    ("31020011", "13_C"), ("31020012", "14_N"), ("31020013", "15_N"), ("31020020", "16_O"),
    ("31020021", "17_O"), ("31020022", "18_O"), ("31020023", "20_Ne"), ("31020030", "21_Ne"),
    ("31020031", "22_Ne"), ("31020032", "23_Na"), ("31020033", "24_Mg"), ("31020100", "28_Si"),
    ("31020101", "32_S"), ("31020102", "40_Ar"), ("31020103", "56_Fe"),
    ("31021001", "H2"), ("31021002", "H20"), ("31021003", "O2"), ("31021010", "O3"), ("31021011", "N2"),
    ("31021012", "NO"), ("31021013", "CO"), ("31021020", "CO2"), ("31021021", "SO2"), ("31021022", "NH3"),
    ("31021023", "CH4"), ("31021030", "C2H6"), ("31021031", "NSH5"),
    ("31130000", "Sun"), ("31130100", "Mercury"), ("31130200", "Venus"), ("31130300", "Earth"),
    ("31130303", "Moon"), ("31131000", "Mars"), ("31131100", "Jupiter"), ("31131200", "Saturn"),
    ("31131300", "Uranus"), ("31132000", "Neptune"),
])
# The key also gives five examples of numbers. The second is printed without its figure, and
# the third is wrong by the rule of the message.
KEY_NUMBER_EXAMPLES = (("10000001", "+1"), ("10000003", "+"), ("12313101", "+1729"), ("20000001", "-1"),
                       ("20000022", "-10"))

# The authors' symbols whose spelling differs from the short names of `brdecode.language`:
# symbol -> the short name that means the same. Every other symbol must be spelt alike, except
# that nuclides are turned round ("1_H" is "H-1"). "h" is not in the table: no word of
# `brdecode.language` means the Planck constant.
SAME_MEANING = {
    "not equal": "!=", "<= (arrow: is given the value)": ":=", "||": "or", "+": "add", "*": "mul", "-": "sub",
    "^": "pow", "/": "div", ".": "radix point", "i": "im", "mu": "mp/me", "q": "q_e", "h_b": "hbar'", "e_0": "eps0",
    "k": "k_B", "alpha_g": "alpha_G", "m_pl": "m_Pl", "l_pl": "l_Pl", "q_pl": "q_Pl", "e_pl": "E_Pl", "T_pl": "T_Pl",
    "P_pl": "P_Pl", "t_pl": "t_Pl", "Orbits": "orbits", "m": "mass", "r": "radius", "r_ground": "atomic-radius", "e_binding": "ionisation-energy",
    "n_binding": "binding-energy", "Lines": "spectral-lines", "T": "temperature", "P": "luminosity",
    "Orbited_by": "orbited-by", "semimaj_a": "semi-major-axis", "ecc": "eccentricity", "year": "orbital-period",
    "day": "rotation-period", "H20": "H2O", "NSH5": "NH4SH",
}


def agrees(word, reading):
    """Is ``reading``, a short name of `brdecode.language`, what the key says of ``word``?"""
    symbol = KEY[word]
    mass, _, element = symbol.partition("_")
    if mass.isdigit():
        symbol = "%s-%s" % (element, mass)
    return reading == SAME_MEANING.get(symbol, symbol)


# Words whose reading in `brdecode.language` did not come from the digits alone.
FROM_THE_KEY = {
    "31003111": "stated of Earth only and never used again: nothing in the digits says what it means",
    "31003112": "stated of Earth only and never used again: nothing in the digits says what it means",
}
# Words whose reading from the digits differs from the key.
DIFFERS_FROM_THE_KEY = {
    "31002013": "the key says h; the two statements that use the word are true for h-bar and false, by a "
                "factor of the square root of 2 pi, for h",
}

# ----------------------------------------------------------------------------
# Supplementary Material 1 against the digits
# ----------------------------------------------------------------------------
# For a defect of one statement: position of the first copy of the statement ->
# (page of the PDF, origin, what the decoded text has there). A key of the form
# "kind:position" applies to one kind of defect of that statement only.
ORIGIN = {
    # false statements
    "p37.45.7": (10, "encoding", "/ ( * ( x , y ) , y ) = x"),
    "p37.48.1": (10, "encoding", "/ ( * ( x , y ) , x ) = y"),
    "p38.2.2": (10, "encoding", "... = / ( x , * ( y , z ) )"),
    "p38.5.6": (10, "encoding", "... = / ( * ( x , w ) , * ( y , z ) )"),
    "p38.23.7": (10, "encoding", "+ ( 2 . 3333 , 5 . 6667 ) = 8; the digits have 120 (twenty-four) for 20 (eight)"),
    "p40.11.4": (11, "text", "^ ( e , i ( / ( pi , 2 ) ) ) = i ( -1 )"),
    "p44.43.2": (14, "encoding", "mu = 1836 . 15267"),
    "p45.2.4": (14, "encoding", "m_p = * ( 1836 . 15267 , m_e )"),
    "p45.4.2": (14, "encoding", "m_n = * ( 1838 . 68366 , m_e )"),
    "p45.22.6": (14, "text", "l_pl = / ( * ( 2 , * ( G , m_pl ) ) , ^ ( c , 2 ) )"),
    # identities that need positive values
    "p38.33.1": (10, "text", "^ ( * ( x , x ) , 0. 5 ) = x"),
    "p38.40.4": (10, "text", "^ ( ^ ( x , y ) , z ) = ^ ( x , * ( y , z ) )"),
    # statements that cannot be read or compared
    "p39.26.4": (11, "text", "the exponent 0 . 5 stands inside the brackets of the subtraction in both roots"),
    "p45.26.3": (14, "both", "the exponent is 0 . 5 in the text (the digits have 5 / 4^7); the text has "
                             "2 pi where 2 sqrt(pi) is needed"),
    "p47.45.4": (15, "text", "m = * ( * ( 1 . 5347 ) , ^ ( 10 , -19 ) ) , m_pl )"),
    "p47.48.5": (15, "text", "n_binding = * ( * ( 1 . 82034 ) , ^ ( 10 , -22 ) ) , e_pl )"),
    "p48.7.4": (15, "text", "m = * ( * ( 2 . 3011 ) , ^ ( 10 , -19 ) ) , m_pl )"),
    "p48.15.1": (16, "text", "m = * ( * ( 3 . 0538 ) , ^ ( 10 , -19 ) ) , m_pl )"),
    "p63.6.2": (25, "encoding", "ecc = 0 . 05415"),
    # irregular forms
    "p39.9.6": (11, "text", "* ( x , z ) - * ( y , w ): the minus sign is written between its operands"),
    "p45.7.5": (14, "encoding", "7 . 68513"),
    "p47.8.3": (15, "encoding", "r = * ( * ( 5 . 4138 , ^ ( 10 , 19 ) ) , l_pl )"),
    "p60.4.1": (23, "encoding", "0 . 77771 for N2; the digits have 0.52771"),
    "syntax:p60.4.1": (23, "design", "'>= 3 . 83' for CO2 and '>= 1 . 745' for CH4: at least"),
    # values
    "p45.44.2": (14, "encoding", "^ ( 10 , 37 )"),
    "p45.47.3": (14, "text", "3 . 9371 x 10^-29 T_pl, which is 5578 K; the prose of the paper says 5778 K"),
    "p47.18.6": (15, "text", "7 . 6815 x 10^-20 m_pl, less than the 7 . 68513 x 10^-20 given for the proton"),
    "p49.15.5": (16, "encoding", "1 . 29703 x 10^-18 m_pl"),
    "p50.1.7": (17, "encoding", "11 protons, 12 neutrons, 11 electrons"),
    "p57.38.5": (22, "text", "3 . 58293 x 10^-35 l_pl"),
    "p57.42.6": (22, "encoding", "1 . 40979 x 10^50 t_pl"),
    "p57.45.7": (22, "encoding", "9 . 39861 x 10^49 t_pl"),
    "p58.20.3": (23, "encoding", "3 . 7443 x 10^41 l_pl"),
    "p58.23.4": (23, "encoding", "6 . 69505 x 10^45 l_pl"),
    "p58.27.5": (23, "encoding", "3 . 6011 x 10^50 t_pl"),
    "p59.18.2": (23, "text", "3 . 94623 x 10^44 l_pl"),
    "p59.21.3": (23, "text", "3 . 93305 x 10^44 l_pl"),
    "p59.36.5": (23, "text", "0.29453 + 0.300 + 0.139 + 0.110 + 0.028 + 0.147 = 1.0185"),
    "p59.45.6": (23, "text", "m <= 5 . 14725 x 10^18 m_pl"),
    "p59.48.7": (23, "text", "m >= 5 . 14875 x 10^18 m_pl"),
    "p60.29.6": (24, "encoding", "2 . 75271 x 10^-30 T_pl"),
    "p61.6.2": (24, "text", "3 . 26601 x 10^11 m_pl"),
    "p61.41.2": (24, "both", "0 . 017 for N2 (the digits have 0.01605); the fractions of the text add up "
                             "to 0.9886"),
    "p63.15.2": (25, "encoding", "^ ( 10 , 33 )"),
    "p67.8.3": (15, "encoding", "4 . 06063 x 10^28 l_pl in both copies of the text"),
    "copies:p47.32.6": (15, "encoding", "4 . 06063 x 10^28 l_pl in both copies of the text"),
    # the third law
    "kepler:p57.42.6": (22, "text", "the semi-major axis is 3 . 58293 x 10^-35 l_pl in the text too; its period, "
                                    "1 . 40979 x 10^50 t_pl, is right"),
    "kepler:p58.27.5": (23, "encoding", "3 . 6011 x 10^50 t_pl, which satisfies the third law"),
}
# For a whole class of defects: kind used by `check.errata` -> (origin, what the text has)
ORIGIN_OF_KIND = {
    "brackets": ("encoding", "the four brackets are there at the end of the entry of 56_Fe in the text (page 18)"),
    "digits": ("encoding", "the text is in decimal: these exponents, -5 and -6, were not converted"),
    "plus": ("encoding", "the text has '*' in every one of these places"),
    "unit": ("encoding", "the text has t_pl"),
    "names": ("encoding", "the key has one word for Mercury, 31130100"),
    "bounds": ("text", "the text has the same two figures"),
}

# Differences between the decoded text and the digits that no check on the digits could find.
ONLY_BY_COMPARISON = (
    # figures
    ("p40.9.4", 11, "e = 2 . 78183 in the text; the digits have 2.71826, which is right"),
    ("p46.32.2", 14, "abundance of 18_O in the Sun: 1 . 57 x 10^-5 in the text, 1.5075 x 10^-5 in the digits"),
    ("p60.8.2", 23, "argon in the air: 0 . 00930 in the text, 0.00897 in the digits"),
    ("p44.42.4", 14, "1/alpha: 137 . 035999 in the text, 137.03613 in the digits"),
    ("p45.8.5", 14, "mass of the proton: 7 . 68513 in the text, 7.68549 in the digits (with the class digit "
                    "of the fraction put right)"),
    ("p47.32.6", 15, "red line of hydrogen: 4 . 06063 in the text, 4.06079 in the digits"),
    ("p59.40.6", 23, "silicon in the Earth: 0 . 139 in the text, 0.13995 in the digits"),
    ("p60.6.7", 23, "oxygen in the air: 0 . 20862 in the text, 0.20850 in the digits"),
    ("p62.34.4", 25, "hydrogen in Jupiter: 0 . 71 in the text, 0.71027 in the digits"),
    ("p38.15.3", 10, "1/3, and the square roots of 2 and 5: 0 . 333, 1 . 414 and 2 . 2 in the text; the digits "
                     "are closer, 0.33331, 1.41418 and 2.23602"),
    # statements
    ("p44.39.1", 14, "alpha = * ( 7 . 29735 , 0 . 001 ) in the text; the digits write the factor as 10^-3"),
    ("p45.42.2", 21, "the text has 't_pl = l_pl / c' in two of its three copies of the block of constants "
                     "and 'T_pl = e_pl / k', 'P_pl = c^5 / G' in the other; the digits have all three "
                     "statements in each copy"),
    (None, 21, "t_pl = ^ ( / ( * ( h_b , G ) , ^ ( c , 5 ) ) , 0 . 5 ): in the text, not in the digits"),
    (None, 25, "( m = * ( m , 1 ) ), the last line of Neptune's entry: in the text, not in the digits"),
    # brackets
    ("p37.32.3", 10, "eleven statements of the text lack a closing bracket in at least one copy, and the relation "
                     "between alpha and the electric charge has one too many; the digits are balanced there"),
    ("p47.18.6", 15, "mass, radius and binding energy of 1_H: in the text a bracket closes after the mantissa, as "
                     "it does for 2_H, 3_He and 4_He; the digits are right for 1_H"),
    ("p47.28.7", 15, "list of spectral lines: the text opens a bracket before each wavelength and never "
                     "closes it; the digits have a plain list"),
    ("p48.11.4", 16, "composition of the nuclides from 4_He on: '+ ( + ( a , b , c ) )' with a bracket missing "
                     "in the text, 'add(a, b, c)' in the digits"),
)
