"""Reference values against which the Busch-Reddick message is checked.

No value here comes from the message or from its authors' key; the words that
the values are attached to are those of the message. The sources are

* CODATA 2018 recommended values of the fundamental constants;
* the Atomic Mass Evaluation 2020 (atomic masses, binding energies);
* NIST Atomic Spectra Database (hydrogen lines, wavelengths in air; ionisation energy of ¹H);
* the NASA NSSDCA planetary fact sheets, read on 30 December 2026
  (https://nssdc.gsfc.nasa.gov/planetary/factsheet/, pages last updated
  between January 2024 and May 2025).

The message dates from 2009. Where its figures differ from these by a small
amount, the cause may be the age of its sources; the tolerances below are set
with that in mind.

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
import math
from collections import OrderedDict
from fractions import Fraction


def dim(mass=0, length=0, time=0, charge=0, temperature=0):
    """Exponents of kilogram, metre, second, coulomb, kelvin."""
    return (Fraction(mass), Fraction(length), Fraction(time), Fraction(charge), Fraction(temperature))


PLAIN = dim()
MASS, LENGTH, TIME, CHARGE, TEMPERATURE = dim(1), dim(0, 1), dim(0, 0, 1), dim(0, 0, 0, 1), dim(0, 0, 0, 0, 1)
ENERGY, POWER = dim(1, 2, -2), dim(1, 2, -3)

# CODATA 2018 (SI). c, h, e and k are exact by definition.
C = 299792458.0
H = 6.62607015e-34
HBAR = H / (2 * math.pi)
ELEMENTARY_CHARGE = 1.602176634e-19
K_B = 1.380649e-23
G = 6.67430e-11
EPS0 = 8.8541878128e-12
M_E = 9.1093837015e-31
M_P = 1.67262192369e-27
M_N = 1.67492749804e-27
ATOMIC_MASS_UNIT = 1.66053906660e-27
BOHR_RADIUS = 5.29177210903e-11
MEV = 1.602176634e-13
IONISATION_ENERGY_H = 13.598433 * ELEMENTARY_CHARGE     # of ¹H (NIST), not hcR for an infinitely heavy nucleus
PROTON_RADIUS = 0.8414e-15          # rms charge radius; CODATA 2006 gave 0.8768e-15

M_PLANCK = math.sqrt(HBAR * C / G)
L_PLANCK = math.sqrt(HBAR * G / C ** 3)
T_PLANCK = L_PLANCK / C
E_PLANCK = M_PLANCK * C ** 2
TEMP_PLANCK = E_PLANCK / K_B
P_PLANCK = C ** 5 / G
Q_PLANCK = math.sqrt(4 * math.pi * EPS0 * HBAR * C)
ALPHA = ELEMENTARY_CHARGE ** 2 / (4 * math.pi * EPS0 * HBAR * C)
ALPHA_G = G * M_E ** 2 / (HBAR * C)

DAY, HOUR, YEAR = 86400.0, 3600.0, 365.25 * 86400.0

# word of the message -> (value in SI, dimension)
CONSTANT_VALUES = OrderedDict([
    ("31000001", (math.e, PLAIN)),
    ("31000002", (math.pi, PLAIN)),
    ("31002000", (ALPHA, PLAIN)),
    ("31002001", (M_P / M_E, PLAIN)),
    ("31002002", (ALPHA_G, PLAIN)),
    ("31002003", (M_E, MASS)),
    ("31002010", (M_P, MASS)),
    ("31002011", (M_N, MASS)),
    ("31002012", (M_PLANCK, MASS)),
    ("31002013", (HBAR, dim(1, 2, -1))),
    ("31002020", (C, dim(0, 1, -1))),
    ("31002021", (G, dim(-1, 3, -2))),
    ("31002022", (ELEMENTARY_CHARGE, CHARGE)),
    ("31002023", (HBAR, dim(1, 2, -1))),
    ("31002030", (EPS0, dim(-1, -3, 2, 2))),
    ("31002031", (L_PLANCK, LENGTH)),
    ("31002032", (Q_PLANCK, CHARGE)),
    ("31002033", (E_PLANCK, ENERGY)),
    ("31002100", (TEMP_PLANCK, TEMPERATURE)),
    ("31002101", (K_B, dim(1, 2, -2, 0, -1))),
    ("31002102", (P_PLANCK, POWER)),
    ("31002103", (T_PLANCK, TIME)),
])
PLANCK_UNITS = ("31002012", "31002031", "31002032", "31002033", "31002100", "31002102", "31002103")

# Properties: word -> dimension of its value (None: not a quantity).
PROPERTY_DIMENSIONS = {
    "31003010": MASS, "31003011": CHARGE, "31003012": LENGTH, "31003013": LENGTH,
    "31003020": ENERGY, "31003021": ENERGY, "31003022": LENGTH, "31003023": TEMPERATURE,
    "31003030": POWER, "31003031": TIME, "31003032": None, "31003033": LENGTH,
    "31003100": PLAIN, "31003101": TIME, "31003102": TIME, "31003103": None,
    "31003110": None, "31003111": None, "31003112": None,
}

# Nuclides: word -> (symbol, protons, neutrons), as identified from the message.
NUCLIDE_WORDS = OrderedDict([
    ("31020000", ("H-1", 1, 0)), ("31020001", ("H-2", 1, 1)), ("31020002", ("He-3", 2, 1)),
    ("31020003", ("He-4", 2, 2)), ("31020010", ("C-12", 6, 6)), ("31020011", ("C-13", 6, 7)),
    ("31020012", ("N-14", 7, 7)), ("31020013", ("N-15", 7, 8)), ("31020020", ("O-16", 8, 8)),
    ("31020021", ("O-17", 8, 9)), ("31020022", ("O-18", 8, 10)), ("31020023", ("Ne-20", 10, 10)),
    ("31020030", ("Ne-21", 10, 11)), ("31020031", ("Ne-22", 10, 12)), ("31020032", ("Na-23", 11, 12)),
    ("31020033", ("Mg-24", 12, 12)), ("31020100", ("Si-28", 14, 14)), ("31020101", ("S-32", 16, 16)),
    ("31020102", ("Ar-40", 18, 22)), ("31020103", ("Fe-56", 26, 30)),
])
ELEMENT_SYMBOLS = {1: "H", 2: "He", 6: "C", 7: "N", 8: "O", 10: "Ne", 11: "Na", 12: "Mg", 14: "Si", 16: "S",
                   18: "Ar", 26: "Fe"}
# Atomic masses in unified atomic mass units (AME 2020), keyed by (protons, neutrons).
ATOMIC_MASS_U = {
    (1, 0): 1.00782503190, (1, 1): 2.01410177784, (2, 1): 3.01602932197, (2, 2): 4.00260325413,
    (6, 6): 12.0, (6, 7): 13.00335483534, (7, 7): 14.00307400425, (7, 8): 15.00010889827,
    (8, 8): 15.99491461926, (8, 9): 16.99913175595, (8, 10): 17.99915961214, (10, 10): 19.99244017525,
    (10, 11): 20.99384669, (10, 12): 21.991385113, (10, 13): 22.99446691, (11, 12): 22.98976928195,
    (12, 12): 23.985041689, (14, 14): 27.97692653442, (16, 16): 31.97207117354, (18, 22): 39.96238312204,
    (26, 30): 55.934935537,
}
# Total nuclear binding energies in MeV (AME 2020).
BINDING_ENERGY_MEV = {(1, 0): 0.0, (1, 1): 2.224566, (6, 6): 92.161735}
# Hydrogen: the 21 cm line and the first four Balmer lines (in air), in metres.
HYDROGEN_LINES = (0.2110611405, 656.279e-9, 486.135e-9, 434.0472e-9, 410.1734e-9)

MOLECULE_WORDS = OrderedDict([
    ("31021001", ("H2", "molecular hydrogen")), ("31021002", ("H2O", "water")),
    ("31021003", ("O2", "molecular oxygen")), ("31021010", ("O3", "ozone")),
    ("31021011", ("N2", "molecular nitrogen")), ("31021012", ("NO", "nitric oxide")),
    ("31021013", ("CO", "carbon monoxide")), ("31021020", ("CO2", "carbon dioxide")),
    ("31021021", ("SO2", "sulphur dioxide")), ("31021022", ("NH3", "ammonia")),
    ("31021023", ("CH4", "methane")), ("31021030", ("C2H6", "ethane")),
    ("31021031", ("NH4SH", "ammonium hydrosulphide")),
])
# Expected formula of each molecule: {element symbol: atoms}.
MOLECULE_FORMULAS = {
    "31021001": {"H": 2}, "31021002": {"H": 2, "O": 1}, "31021003": {"O": 2}, "31021010": {"O": 3},
    "31021011": {"N": 2}, "31021012": {"N": 1, "O": 1}, "31021013": {"C": 1, "O": 1},
    "31021020": {"C": 1, "O": 2}, "31021021": {"S": 1, "O": 2}, "31021022": {"N": 1, "H": 3},
    "31021023": {"C": 1, "H": 4}, "31021030": {"C": 2, "H": 6}, "31021031": {"N": 1, "S": 1, "H": 5},
}

BODY_WORDS = OrderedDict([
    ("31130000", ("Sun", "the star")),
    ("31130100", ("Mercury", "first planet, as named in the list of planets")),
    ("31330100", ("Mercury*", "first planet, under the word that heads its entry")),
    ("31130200", ("Venus", "second planet")),
    ("31130300", ("Earth", "third planet")),
    ("31130303", ("Moon", "satellite of the third planet")),
    ("31131000", ("Mars", "fourth planet")),
    ("31131100", ("Jupiter", "fifth planet")),
    ("31131200", ("Saturn", "sixth planet")),
    ("31131300", ("Uranus", "seventh planet")),
    ("31132000", ("Neptune", "eighth planet")),
])

# ----------------------------------------------------------------------------
# Reference values of the properties of each thing described by the message.
# REFERENCE[(thing, property)] = {"value": x, "tolerance": t}            for "="
#                                {"low": a, "high": b, "nominal": n, ...} for bounds
# A missing "low" or "high" means that the source gives no such figure; the
# bound is then only required to lie on the right side of "nominal".
# ----------------------------------------------------------------------------
REFERENCE = {}
SOURCES = {}


def _put(thing, prop, source, **spec):
    REFERENCE[(thing, prop)] = spec
    SOURCES[(thing, prop)] = source


CODATA = "CODATA 2018"
for _word, _mass, _charge in (("31003001", M_P, -1), ("31003002", M_N, 0), ("31003003", M_E, 1)):
    _put(_word, "31003010", CODATA, value=_mass, tolerance=5e-4)
    # charges in the message's own convention: the electron carries +q_e
    _put(_word, "31003011", CODATA, value=_charge * ELEMENTARY_CHARGE, tolerance=5e-4)
_put("31003001", "31003012", "CODATA 2018 (0.8414 fm); CODATA 2006 gave 0.8768 fm", value=PROTON_RADIUS,
     tolerance=0.05)
_put("31003003", "31003012", "no measured size", value=0.0, tolerance=0.0)

AME = "AME 2020"
for _word, (_symbol, _z, _n) in NUCLIDE_WORDS.items():
    _put(_word, "31003010", AME, value=ATOMIC_MASS_U[(_z, _n)] * ATOMIC_MASS_UNIT, tolerance=1e-4)
    if (_z, _n) in BINDING_ENERGY_MEV:
        _put(_word, "31003021", AME, value=BINDING_ENERGY_MEV[(_z, _n)] * MEV, tolerance=1e-3)
_put("31020000", "31003013", CODATA, value=BOHR_RADIUS, tolerance=1e-3)
_put("31020000", "31003020", "NIST ASD", value=IONISATION_ENERGY_H, tolerance=1e-3)
_put("31020000", "31003022", "NIST ASD; 21 cm line", values=HYDROGEN_LINES, tolerance=1e-3)

NASA = "NASA fact sheet"
_put("31130000", "31003010", NASA, value=1.9884e30, tolerance=5e-3)
_put("31130000", "31003012", NASA, value=6.957e8, tolerance=5e-3)
_put("31130000", "31003023", NASA + " (5772 K); earlier editions gave 5778 K", value=5772.0, tolerance=0.02)
_put("31130000", "31003030", NASA + " (3.828e26 W); earlier editions gave 3.846e26 W", value=3.828e26,
     tolerance=0.02)
_put("31130000", "31003031", "4.57 Gyr, the usual figure; not on the NASA page", value=4.57e9 * YEAR,
     tolerance=0.02)

# mass kg; radii m (equatorial, polar, mean); semi-major axis m; eccentricity;
# orbital period days; rotation period hours (sign dropped); temperature K as
# (low, high, nominal); mass of the atmosphere kg (None: no figure)
_BODIES = OrderedDict([
    ("31330100", (0.33010e24, 2440.5e3, 2438.3e3, 2439.7e3, 57.909e9, 0.2056, 87.969, 1407.6,
                  (None, None, 440.0), 1.0e4)),
    ("31130200", (4.8673e24, 6051.8e3, 6051.8e3, 6051.8e3, 108.210e9, 0.0068, 224.701, 5832.6,
                  (None, None, 737.0), 4.8e20)),
    ("31130300", (5.9722e24, 6378.137e3, 6356.752e3, 6371.0e3, 149.598e9, 0.0167, 365.256, 23.9345,
                  (None, None, 288.0), 5.1e18)),
    # the fact sheet gives 95 K to 390 K at the equator; the minimum is lower near the poles,
    # so only the upper figure is used as a bound
    ("31130303", (0.07346e24, 1738.1e3, 1736.0e3, 1737.4e3, 0.3844e9, 0.0549, 27.3217, 655.720,
                  (None, 390.0, 270.4), 2.5e4)),
    ("31131000", (0.64169e24, 3396.2e3, 3376.2e3, 3389.5e3, 227.956e9, 0.0935, 686.980, 24.6229,
                  (None, None, 214.0), 2.5e16)),
    ("31131100", (1898.13e24, 71492e3, 66854e3, 69911e3, 778.479e9, 0.0487, 4332.589, 9.9250,
                  (None, None, 165.0), None)),
    ("31131200", (568.32e24, 60268e3, 54364e3, 58232e3, 1432.041e9, 0.0520, 10755.699, 10.656,
                  (None, None, 134.0), None)),
    ("31131300", (86.811e24, 25559e3, 24973e3, 25362e3, 2867.043e9, 0.0469, 30685.400, 17.24,
                  (None, None, 76.0), None)),
    ("31132000", (102.409e24, 24764e3, 24341e3, 24622e3, 4514.953e9, 0.0097, 60189.018, 16.11,
                  (None, None, 72.0), None)),
])
for _word, (_m, _req, _rpol, _rmean, _a, _e, _porb, _prot, _temp, _atm) in _BODIES.items():
    _put(_word, "31003010", NASA, value=_m, tolerance=5e-3)
    _put(_word, "31003012", NASA, value=_rmean, low=_rpol, high=_req, nominal=_rmean, tolerance=5e-3)
    _put(_word, "31003033", NASA, value=_a, tolerance=5e-3)
    _put(_word, "31003100", NASA + "; this figure changes between editions", value=_e, tolerance=0.2)
    # published periods of the outer planets differ by up to 0.7 % (Saturn: 10,756 to 10,832 days)
    _put(_word, "31003101", NASA, value=_porb * DAY, tolerance=1e-2)
    _put(_word, "31003102", NASA, value=_prot * HOUR, tolerance=0.01)
    _put(_word, "31003023", NASA, value=_temp[2], low=_temp[0], high=_temp[1], nominal=_temp[2], tolerance=0.03)
    if _atm is not None:
        _put(_word + "/31003110", "31003010", NASA, value=_atm, tolerance=0.05)
# Mercury: the fact sheet gives an upper limit for the mass of the exosphere.
REFERENCE[("31330100/31003110", "31003010")] = {"at_most": 1.0e4}

# Composition of atmospheres by volume (NASA fact sheets), for the species the
# message can name. Earth: dry air.
# A gas is compared when its share is at least MAIN_GAS. GAS_TOLERANCE is wide because the
# figures for Mars have changed between editions of the fact sheet.
MAIN_GAS, GAS_TOLERANCE = 0.01, 0.2
ATMOSPHERES = {
    "31130200": {"31021020": 0.965, "31021011": 0.035, "31021021": 150e-6, "31020102": 70e-6,
                 "31021013": 17e-6, "31020003": 12e-6, "31020023": 7e-6, "31021002": 20e-6},
    "31130300": {"31021011": 0.7808, "31021003": 0.2095, "31020102": 9340e-6, "31021020": 420e-6,
                 "31020023": 18.18e-6, "31020003": 5.24e-6, "31021023": 1.94e-6, "31021001": 0.55e-6},
    "31131000": {"31021020": 0.951, "31021011": 0.0259, "31020102": 0.0194, "31021003": 0.0016,
                 "31021013": 0.0006, "31021002": 210e-6, "31021012": 100e-6, "31020023": 2.5e-6},
}
