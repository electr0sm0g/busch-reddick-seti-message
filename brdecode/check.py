"""The Busch-Reddick SETI test message (arXiv:0911.3976, 2009), checked in full.

The message has 14,245 words: 486 top-level items, 162 of them distinct (one,
the entry of hydrogen, in two versions), each sent two to six times. They
divide into 738 statements. This module gives every one of them a verdict and
prints the complete reading.

* Arithmetic, identities and assumptions are judged by the language module.
* More than half of the message is a set of records: a name followed by a
  list of statements about it (a particle, a nuclide, a molecule, the Sun, a
  planet, an atmosphere). Each line of a record is evaluated with its
  dimension and compared with a reference value. When a line does not have
  the dimension its property requires, or does not agree with the reference,
  it is read again under four hypotheses, alone and combined, and the
  smallest set that restores agreement is reported as a defect of the source:

      plus    every two-argument "add" stands for "mul"
      sign    the exponent of ten has the wrong sign
      unit    another Planck unit was meant
      si      the figure was left in SI units

* Seven audits run over the whole message: bracket balance, digits outside
  the base, copies of one entry that differ, names used but never defined,
  pairs of bounds that exclude each other, the composition of each nuclide
  against its mass, and the third law of Kepler from the stated masses, axes
  and periods.

Everything above uses the digits and the reference values only. The last
sections of the report compare the result with what the authors published
(`brdecode.authors`): their key, and for each defect what their own
decoded text has in the same place.

Run:  python -m brdecode check

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
import math
from collections import Counter, OrderedDict
from fractions import Fraction

from . import authors
from . import language as lang
from . import reference as ref
from .language import (Evaluator, Formal, IllTyped, Mixture, Quantity, Undefined, Unknown,
                                     label, where)

SI = "SI"                      # pseudo-name: one SI unit of the expected dimension
MASS_WORD, ORBITED_BY, ORBITS = "31003010", "31003032", "31003103"
AXIS_WORD, PERIOD_WORD = "31003033", "31003101"
KEPLER_TOLERANCE = 0.01


def short_name(word):
    """What `brdecode.language` calls a word of the message."""
    return (lang.STRUCTURE.get(word) or lang.RELATIONS.get(word) or lang.OPERATORS.get(word)
            or lang.NAMES[word][0])


def thing_of(context):
    return "/".join(context)


def thing_label(context):
    return " / ".join(label(w) for w in context)


# ----------------------------------------------------------------------------
# Reading one quantity under the hypotheses
# ----------------------------------------------------------------------------
def exponents_of_ten(tree):
    """Token numbers of n in pow(10, n)."""
    return [n[2][1][3] for n in lang.walk(tree)
            if n[0] == "call" and n[1] == "pow" and n[2][0][0] == "num" and n[2][0][1] == 10
            and n[2][1][0] == "num"]


def binary_adds(tree):
    return sum(1 for n in lang.walk(tree) if n[0] == "call" and n[1] == "add" and len(n[2]) == 2)


def readings(tree, values, expected):
    """(changes, value) for the expression as written and then under every
    combination of hypotheses, fewest changes first."""
    exponents, adds = exponents_of_ten(tree), binary_adds(tree)
    units = sorted(set(w for w in lang.names_of(tree) if w in ref.PLANCK_UNITS))
    unit_options = [None]
    if len(units) == 1 and expected is not None:
        for other in ref.PLANCK_UNITS:
            if other != units[0] and ref.CONSTANT_VALUES[other][1] == expected:
                unit_options.append(("unit", units[0], other))
        unit_options.append(("si", units[0], SI))
    combos = []
    for plus in ((False, True) if adds else (False,)):
        for sign in ((False, True) if exponents else (False,)):
            for unit in unit_options:
                changes = (["plus"] if plus else []) + (["sign"] if sign else []) + ([unit] if unit else [])
                combos.append((len(changes), len(combos), plus, sign, unit, changes))
    for _, _, plus, sign, unit, changes in sorted(combos):
        names, replace = values, {}
        if unit is not None:
            replace = {unit[1]: unit[2]}
            if unit[0] == "si":
                names = dict(values)
                names[SI] = Quantity(1.0, expected)
        try:
            value = Evaluator(names, {}, {}, plus, exponents if sign else (), replace).ev(tree)
        except (IllTyped, Unknown, Undefined):
            continue
        yield changes, value


def describe_changes(changes, tree):
    out = []
    for change in changes:
        if change == "plus":
            count = binary_adds(tree)
            out.append("'add' read as 'mul' (%d place%s)" % (count, "" if count == 1 else "s"))
        elif change == "sign":
            out.append("sign of the exponent of ten reversed")
        elif change[0] == "unit":
            out.append("%s read as %s" % (label(change[1]), label(change[2])))
        else:
            out.append("figure taken as SI units, not as a multiple of %s" % label(change[1]))
    return out


def _relative(value, reference):
    if reference == 0:
        return 0.0 if value == 0 else float("inf")
    return abs(value / reference - 1.0)


def agreement(relation, value, spec):
    """(agrees, reference, ratio, kind of reference) for a real SI value."""
    tolerance = spec.get("tolerance", 0.0) + 1e-4          # 1e-4: precision of a seven-digit fraction
    if "at_most" in spec:
        return value <= spec["at_most"], spec["at_most"], value / spec["at_most"], "upper limit"
    if relation == "=":
        reference = spec["value"]
        ratio = value / reference if reference else (1.0 if value == 0 else float("inf"))
        return _relative(value, reference) <= tolerance, reference, ratio, "value"
    side = "high" if relation == "<=" else "low"
    if spec.get(side) is not None:
        reference = spec[side]
        return _relative(value, reference) <= tolerance, reference, value / reference, "bound"
    nominal = spec.get("nominal", spec.get("value"))
    if relation == "<=":
        ok = nominal <= value * (1 + tolerance) and value <= 10 * nominal
    else:
        ok = value <= nominal * (1 + tolerance) and value >= nominal / 10
    return ok, nominal, value / nominal, "typical value"


def judge_quantity(relation, tree, values, expected, spec):
    """Verdict for ``property relation tree``."""
    typed, chosen = None, None
    for changes, value in readings(tree, values, expected):
        items = value[1] if isinstance(value, tuple) and value[0] == "seq" else [value]
        if len(items) == 1 and isinstance(items[0], Quantity) and items[0].d == ref.PLAIN and items[0].v == 0:
            items = [Quantity(Fraction(0), expected)]         # a bare zero has any dimension
        if not all(isinstance(q, Quantity) and q.d == expected for q in items):
            continue
        numbers = [complex(lang._float(q.v)) for q in items]
        if any(abs(z.imag) > 1e-12 * max(1.0, abs(z)) for z in numbers):
            continue
        numbers = [z.real for z in numbers]
        if typed is None:
            typed = (changes, numbers)
        if spec is None:
            break
        if "values" in spec:
            checks = [agreement(relation, x, {"value": r, "tolerance": spec["tolerance"]})
                      for x, r in zip(numbers, spec["values"])]
            ok = len(numbers) == len(spec["values"]) and all(c[0] for c in checks)
            detail = [(c[1], c[2], c[3]) for c in checks]
        else:
            check = agreement(relation, numbers[0], spec)
            ok, detail = check[0], [(check[1], check[2], check[3])]
        if ok:
            chosen = (changes, numbers, detail)
            break
        if typed is not None and len(typed) == 2 and typed[0] == changes:
            typed = (changes, numbers, detail)
    if chosen is not None:
        changes, numbers, detail = chosen
        return {"verdict": "AGREES" if not changes else "AGREES-AFTER", "values": numbers, "detail": detail,
                "changes": describe_changes(changes, tree), "change_kinds": [c if isinstance(c, str) else c[0]
                                                                              for c in changes]}
    if typed is None:
        return {"verdict": "ILL-TYPED", "why": "no reading has the dimension of the property"}
    changes, numbers = typed[0], typed[1]
    result = {"values": numbers, "changes": describe_changes(changes, tree),
              "change_kinds": [c if isinstance(c, str) else c[0] for c in changes]}
    if spec is None:
        result["verdict"] = "NO-REFERENCE" if not changes else "READ-AFTER"
    else:
        result["verdict"] = "DIFFERS"
        result["detail"] = typed[2] if len(typed) > 2 else []
        diagnose(result, tree, spec)
    return result


def mantissa_of(tree):
    """The first numeral with a fraction word, else the first numeral."""
    numerals = [n for n in lang.walk(tree) if n[0] == "num" and n[4]]
    inexact = [n for n in numerals if not n[2]]
    return (inexact or numerals or [None])[0]


def diagnose(result, tree, spec):
    """For a value that differs from its reference: is only the power of ten
    wrong, and how would the reference be written?"""
    notes = []
    for value, (reference, ratio, kind) in zip(result["values"], result.get("detail", [])):
        if not reference or not value or ratio <= 0:
            continue
        power = int(round(math.log10(ratio)))
        if power and abs(ratio / 10.0 ** power - 1.0) <= spec.get("tolerance", 0.0) + 1e-4:
            notes.append("the digits agree with the reference; the power of ten is off by %+d" % power)
        elif abs(ratio - 1.0) > 0 and kind in ("value", "bound"):
            numeral = mantissa_of(tree)
            if numeral is not None and numeral[1] and 0.05 < ratio < 20 and len(result["values"]) == 1:
                wanted = abs(float(numeral[1])) / ratio
                notes.append("the reference would be written %s where the message has %s"
                             % (lang.base4_float(wanted), lang.base4(abs(numeral[1]))))
    if notes:
        result["diagnosis"] = notes


def judge_mixture(tree, values, thing):
    """property = op(property, sum of fraction x species): the fractions must
    add up to one, and in an atmosphere whose composition the fact sheet gives,
    the gases above one per cent must also agree with it. The four other
    compositions have no reference here: only their sum is judged."""
    for plus in (False, True):
        try:
            value = Evaluator(values, {}, {}, plus).ev(tree)
        except (IllTyped, Unknown, Undefined):
            continue
        if isinstance(value, Mixture):
            terms = OrderedDict((k, float(v)) for k, v in value.formal.terms.items())
            total = sum(terms.values())
            result = {"verdict": "AGREES" if abs(total - 1.0) <= 2e-3 else "DIFFERS", "mixture": terms,
                      "total": total, "changes": describe_changes(["plus"], tree) if plus else [],
                      "change_kinds": ["plus"] if plus else []}
            if result["verdict"] == "AGREES" and plus:
                result["verdict"] = "AGREES-AFTER"
            expected = ref.ATMOSPHERES.get(thing.split("/")[0]) if "/" in thing else None
            if expected:
                result["compared"] = [(k, terms[k], expected[k]) for k in terms if k in expected]
                if any(abs(float(terms.get(k, 0)) / share - 1.0) > ref.GAS_TOLERANCE
                       for k, share in expected.items() if share >= ref.MAIN_GAS):
                    result["verdict"] = "DIFFERS"
            return result
    return {"verdict": "ILL-TYPED", "why": "not a property times a sum of fractions"}


def digit_changes(words, first_index):
    """Every change of one digit in one number word: (description, words)."""
    for i, word in enumerate(words):
        if word[0] not in "12":
            continue
        for position in range(1, len(word)):
            for digit in "0123":
                if digit != word[position]:
                    changed = word[:position] + digit + word[position + 1:]
                    yield ("%s for %s at %s" % (changed, word, where(first_index + i)),
                           words[:i] + [changed] + words[i + 1:])


def _strict_relation(words, first_index, tolerant=False):
    ctoks = [lang.Token(first_index + i, w) for i, w in enumerate(words)]
    try:
        tree = lang.Parser(ctoks[1:-1], tolerant).statement()
    except (lang.ParseError, IndexError):
        return None
    if tree[0] != "rel" or tree[2][0] != "name":
        return None
    return tree


def judge_member(toks, statement, values):
    """A line of a record."""
    words = [t.word for t in toks[statement.start:statement.stop + (1 if statement.group.closed else 0)]]
    thing = thing_of(statement.context)
    supplied = 0
    if not statement.group.closed:
        # the entry lost its closing brackets (see build_tree): supply them
        for supplied in range(1, 6):
            if _strict_relation(words + [lang.CLOSE] * supplied, statement.start) is not None:
                break
        words = words + [lang.CLOSE] * supplied
    ctoks = [lang.Token(statement.start + i, w) for i, w in enumerate(words)]
    tree, notes, error = lang.parse(ctoks[1:-1])
    if error is not None:
        result = {"verdict": "MALFORMED", "why": error.message, "at": error.index, "notes": []}
        fixes = []
        for description, candidate in lang.bracket_moves(words, statement.start):
            ctree = _strict_relation(candidate, statement.start)
            if ctree is None or candidate in [f[1] for f in fixes]:
                continue
            sub = _judge_relation(ctree, values, thing)
            if sub["verdict"] in ("AGREES", "DIFFERS", "NO-REFERENCE"):
                fixes.append((description, candidate, sub, ctree))
        fixes.sort(key=lambda f: f[2]["verdict"] != "AGREES")
        if fixes:
            result.update(repairs=[fixes[0][0]], repaired=fixes[0][2], repaired_tree=fixes[0][3])
        return result
    if supplied:
        notes = notes + [(statement.stop - 1, "%d closing bracket%s supplied at the end of the line"
                          % (supplied - 1, "" if supplied == 2 else "s"))] if supplied > 1 else notes
    if tree[0] == "flag":
        return {"verdict": "STATED", "tree": tree, "notes": notes}
    if tree[0] == "fact":
        return {"verdict": "FACT", "tree": tree, "notes": notes,
                "relation": tree[1], "objects": [a[1] for a in tree[2] if a[0] == "name"]}
    if tree[0] == "expr":
        try:
            value = Evaluator(values).ev(tree[1])
        except (IllTyped, Unknown, Undefined) as problem:
            return {"verdict": "ILL-TYPED", "why": str(problem), "tree": tree, "notes": notes}
        if not isinstance(value, Formal):
            return {"verdict": "ILL-TYPED", "why": "a bare expression that is not a formula", "tree": tree,
                    "notes": notes}
        return {"verdict": "DEFINITION", "tree": tree, "notes": notes, "formula": value.terms}
    if tree[2][0] != "name" or lang.NAMES.get(tree[2][1], ("", "", ""))[2] != "property":
        return {"verdict": "ILL-TYPED", "why": "the left side is not a property", "tree": tree, "notes": notes}
    result = _judge_relation(tree, values, thing)
    result.update(tree=tree, notes=notes)
    if not all(n[4] for n in lang.walk(tree) if n[0] == "num"):
        result["verdict"] = "UNREADABLE"
        result["why"] = "a number has no fraction digits"
    elif result["verdict"] == "DIFFERS":
        fixes = []
        for description, candidate in digit_changes(words, statement.start):
            ctree = _strict_relation(candidate, statement.start, bool(notes))
            if ctree is None:
                continue
            sub = _judge_relation(ctree, values, thing)
            if sub["verdict"] in ("AGREES", "AGREES-AFTER"):
                fixes.append((_worst_ratio(sub), description, _outcome(sub)))
        if "mixture" in result:
            # many digits can restore the sum: keep the change that also agrees best with the reference
            fixes = sorted(fixes)[:1] if result.get("compared") else []
        if fixes:
            # a possibility, not a diagnosis: the change brings the line within its tolerance
            result["digit_repairs"] = [description for _, description, _ in fixes]
            result["digit_repair_outcomes"] = [outcome for _, _, outcome in fixes]
    return result


def _outcome(result):
    """What a repaired line then says, in a few words."""
    if "mixture" in result:
        return "fractions then add up to %.4f" % result["total"]
    return "ratio to the reference then %s" % ", ".join("%.4g" % ratio for _, ratio, _ in result["detail"])


def digit_repair_text(result, limit):
    return ["%s (%s)" % pair for pair in zip(result.get("digit_repairs", []),
                                             result.get("digit_repair_outcomes", []))][:limit]


def _worst_ratio(result):
    """Largest |log(stated / reference)| over the species that have a reference."""
    return max([abs(math.log(stated / expected)) for _, stated, expected in result.get("compared", [])
                if stated > 0 and expected > 0] or [0.0])


def _judge_relation(tree, values, thing):
    _, relation, left, right = tree
    prop = left[1]
    if right[0] == "call" and len(right[2]) == 2 and right[2][0][0] == "name" and right[2][0][1] == prop:
        result = judge_mixture(right, values, thing)
    else:
        expected = ref.PROPERTY_DIMENSIONS.get(prop)
        if expected is None:
            return {"verdict": "ILL-TYPED", "why": "this property takes no quantity", "property": prop,
                    "relation": relation}
        result = judge_quantity(relation, right, values, expected, ref.REFERENCE.get((thing, prop)))
        result["source"] = ref.SOURCES.get((thing, prop))
    result.update(property=prop, relation=relation)
    return result


# ----------------------------------------------------------------------------
# Audits over whole records and over the whole message
# ----------------------------------------------------------------------------
def audit_bounds(members):
    """Pairs 'property <= a', 'property >= b' in one record with a < b."""
    out, table = [], OrderedDict()
    for statement in members:
        result = statement.result
        if result.get("relation") in ("<=", ">=") and result.get("values"):
            # setdefault twice: the first copy of each bound is the one reported
            table.setdefault((statement.context, result["property"]), {}).setdefault(
                result["relation"], (statement, result["values"][0]))
    for (context, prop), pair in table.items():
        if "<=" in pair and ">=" in pair and pair["<="][1] < pair[">="][1] * (1 - 1e-12):
            out.append({"context": context, "property": prop, "upper": pair["<="][1], "lower": pair[">="][1],
                        "at": (pair["<="][0].start, pair[">="][0].start)})
    return out


def audit_orbits(members):
    """'A is orbited by B' needs an entry for B that says 'B orbits A'."""
    orbited, orbits, entries = [], {}, set()
    for statement in members:
        entries.add(statement.context[0])
        result = statement.result
        if result["verdict"] != "FACT":
            continue
        if result["relation"] == ORBITED_BY:
            for other in result["objects"]:
                orbited.append((statement.context[0], other, statement.start))
        elif result["relation"] == ORBITS:
            orbits[statement.context[0]] = result["objects"]
    problems, seen = [], set()
    for primary, other, at in orbited:
        if (primary, other) in seen:
            continue
        seen.add((primary, other))
        if other not in entries:
            problems.append({"primary": primary, "satellite": other, "at": at, "why": "no entry under this word"})
        elif primary not in orbits.get(other, []):
            problems.append({"primary": primary, "satellite": other, "at": at,
                             "why": "its entry does not say that it orbits %s" % label(primary)})
    return problems


def audit_kepler(members):
    """The third law, inside the message: the stated period of each body
    against 2 pi sqrt(a^3 / (G (M + m))) from its stated semi-major axis, its
    stated mass and the stated mass of the body it orbits. The values are
    those read under the hypotheses of `readings`, so a wrong unit, 'add' for
    'mul' or a wrong sign of an exponent does not hide the figure. (The signs
    concerned are those of the mass of the Sun, the axis of Venus and the
    period of Mercury.)"""
    table = OrderedDict()
    for statement in members:
        if len(statement.context) != 1:
            continue
        result, row = statement.result, table.setdefault(statement.context[0], {})
        if result["verdict"] == "FACT" and result["relation"] == ORBITS and result["objects"]:
            row.setdefault("primary", result["objects"][0])
        elif (result.get("relation") == "=" and result.get("values")
              and result.get("property") in (MASS_WORD, AXIS_WORD, PERIOD_WORD)):
            row.setdefault(result["property"], (result["values"][0], statement.start))
    out = []
    for body, row in table.items():
        primary = {"31130100": "31330100"}.get(row.get("primary"), row.get("primary"))
        if AXIS_WORD not in row or PERIOD_WORD not in row or MASS_WORD not in table.get(primary, {}):
            continue
        total = table[primary][MASS_WORD][0] + row.get(MASS_WORD, (0.0, None))[0]
        axis, period = row[AXIS_WORD][0], row[PERIOD_WORD][0]
        expected = 2 * math.pi * math.sqrt(axis ** 3 / (ref.G * total))
        out.append({"body": body, "primary": primary, "axis": axis, "period": period, "expected": expected,
                    "ratio": period / expected, "at": (row[AXIS_WORD][1], row[PERIOD_WORD][1]),
                    "axis_for_period": (ref.G * total * (period / (2 * math.pi)) ** 2) ** (1.0 / 3),
                    "problem": abs(period / expected - 1.0) > KEPLER_TOLERANCE})
    return out


def with_planck_constant(toks, sts, values):
    """The statements that use the word 31002013, judged again with h in the
    place of h-bar: (statement, verdict with h-bar, verdict with h)."""
    word = "31002013"
    changed = dict(values)
    changed[word] = Quantity(ref.H, values[word].d)
    out, seen = [], set()
    for statement in sts:
        words = tuple(t.word for t in toks[statement.start:statement.stop + 1])
        if statement.kind != "simple" or word not in words or words in seen:
            continue
        seen.add(words)
        out.append((statement, statement.result, lang.judge(toks, statement, changed)))
    return out


def audit_nuclides(members):
    """The composition written in a nuclide's entry against the mass written
    in the same entry."""
    out, composition, mass = [], {}, {}
    for statement in members:
        word = statement.context[0]
        if word not in ref.NUCLIDE_WORDS or len(statement.context) != 1:
            continue
        result = statement.result
        if result["verdict"] == "DEFINITION" and word not in composition:
            terms = result["formula"]
            composition[word] = (int(terms.get("31003001", 0)), int(terms.get("31003002", 0)),
                                 int(terms.get("31003003", 0)), statement.start)
        elif result.get("property") == MASS_WORD and word not in mass:
            values = result.get("values") or (result.get("repaired") or {}).get("values")
            if values:
                mass[word] = values[0]
    for word, (protons, neutrons, electrons, at) in composition.items():
        entry = {"word": word, "protons": protons, "neutrons": neutrons, "electrons": electrons, "at": at}
        if protons != electrons:
            entry["problem"] = "not neutral"
        if word in mass:
            in_u = mass[word] / ref.ATOMIC_MASS_UNIT
            entry["mass_u"] = in_u
            expected = ref.ATOMIC_MASS_U.get((protons, neutrons))
            entry["expected_u"] = expected
            if expected is None or abs(in_u / expected - 1) > 1e-4:
                best = min(ref.ATOMIC_MASS_U.items(), key=lambda kv: abs(in_u / kv[1] - 1))
                entry["problem"] = "the mass is that of %s%s" % (
                    ref.ELEMENT_SYMBOLS.get(best[0][0], "Z=%d" % best[0][0]) + "-%d" % sum(best[0]),
                    "" if abs(in_u / best[1] - 1) <= 1e-4 else " (nearest)")
                entry["matches"] = best[0]
        out.append(entry)
    return out


def audit_molecules(members):
    """Alternatives inside a formula must be isotopes of one element; the
    formula is compared with the name given to the word."""
    out = []
    for statement in members:
        word = statement.context[0]
        if word not in ref.MOLECULE_WORDS or statement.result["verdict"] != "DEFINITION":
            continue
        atoms, problem = Counter(), None
        for key, count in statement.result["formula"].items():
            isotopes = key if isinstance(key, tuple) else (key,)
            charges = set(ref.NUCLIDE_WORDS[i][1] for i in isotopes if i in ref.NUCLIDE_WORDS)
            if len(charges) != 1 or any(i not in ref.NUCLIDE_WORDS for i in isotopes):
                problem = "alternatives that are not isotopes of one element"
                continue
            atoms[ref.ELEMENT_SYMBOLS[charges.pop()]] += int(count)
        if problem is None and dict(atoms) != ref.MOLECULE_FORMULAS[word]:
            problem = "formula differs from %s" % ref.MOLECULE_WORDS[word][0]
        out.append({"word": word, "atoms": dict(atoms), "problem": problem, "at": statement.start})
    return out


def audit_names(toks, top, sts):
    """Where each name is defined and how often it is used."""
    defined, used = {}, Counter(t.word for t in toks if t.kind == "name")
    for group in top:
        items = group.items
        if (len(items) >= 3 and not isinstance(items[0], lang.Group) and items[0].kind == "name"
                and not isinstance(items[1], lang.Group) and items[1].kind == "rel" and items[1].text == "="):
            defined.setdefault(items[0].word, []).append(group.start)
    return defined, used


def audit_copies(toks, top):
    """The distinct top-level items, and the records sent under one heading
    whose copies are not word for word the same."""
    distinct, records = OrderedDict(), set()
    for group in top:
        key = tuple(t.word for t in toks[group.start:group.stop + (1 if group.closed else 0)])
        distinct.setdefault(key, []).append(group.start)
        if lang._is_record(group):
            records.add(key)
    keys, out = list(distinct), []
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            if len(a) == len(b) and a in records and b in records and a[1] == b[1]:
                different = [n for n, (x, y) in enumerate(zip(a, b)) if x != y]
                if 0 < len(different) <= 3:
                    out.append({"first": distinct[a], "second": distinct[b], "heading": a[1],
                                "words": [(n, a[n], b[n]) for n in different]})
    return distinct, out


# ----------------------------------------------------------------------------
# The whole analysis
# ----------------------------------------------------------------------------
_CACHE = {}


def analyse():
    if "facts" in _CACHE:
        return _CACHE["facts"]
    toks = lang.tokens()
    top, bracket_defects = lang.build_tree(toks)
    sts = lang.statements(top)
    values = lang.name_values()
    memo = {}
    for statement in sts:
        key = (statement.kind, statement.context, tuple(t.word for t in toks[statement.start:statement.stop + 1]))
        if key not in memo:
            if statement.kind == "member":
                result = judge_member(toks, statement, values)
            else:
                result = lang.judge(toks, statement, values)
                if result["verdict"] in ("FALSE", "MALFORMED"):
                    result["repairs"] = lang.repairs(toks, statement, values)
            memo[key] = (result, [])
        statement.result = memo[key][0]
        memo[key][1].append(statement)
    members = [s for s in sts if s.kind == "member"]
    distinct_items, near_copies = audit_copies(toks, top)
    defined, used = audit_names(toks, top, sts)
    facts = {
        "tokens": toks, "top": top, "statements": sts, "bracket_defects": bracket_defects,
        "balance": lang.raw_balance(toks), "distinct": list(memo.values()),
        "distinct_items": distinct_items, "near_copies": near_copies,
        "defined": defined, "used": used,
        "bounds": audit_bounds(members), "orbits": audit_orbits(members),
        "nuclides": audit_nuclides(members), "molecules": audit_molecules(members),
        "kepler": audit_kepler(members), "planck_constant": with_planck_constant(toks, sts, values),
        "bad_digits": [t.index for t in toks if t.bad],
        "word_classes": Counter(t.word[0] for t in toks),
        "vocabulary": Counter(t.word for t in toks),
    }
    facts["verdicts"] = Counter(s.result["verdict"] for s in sts)
    facts["distinct_verdicts"] = Counter(result["verdict"] for result, _ in facts["distinct"])
    _CACHE["facts"] = facts
    return facts


# ----------------------------------------------------------------------------
# Report
# ----------------------------------------------------------------------------
UNITS = {ref.MASS: "kg", ref.LENGTH: "m", ref.TIME: "s", ref.CHARGE: "C", ref.TEMPERATURE: "K",
         ref.ENERGY: "J", ref.POWER: "W", ref.PLAIN: ""}


def positions(group_of_statements, limit=6):
    places = [where(s.start) for s in group_of_statements]
    shown = ", ".join(places[:limit])
    return shown + (", ..." if len(places) > limit else "")


def verdict_text(result, order=None):
    """One line that explains a verdict."""
    verdict = result["verdict"]
    if verdict == "TRUE":
        if "tested" in result:
            return "TRUE (%d case%s)" % (result["tested"], "" if result["tested"] == 1 else "s")
        return "TRUE"
    if verdict == "TRUE-POSITIVE":
        return "TRUE for positive values only (%d of %d cases fail, e.g. %s)" % (
            result["failures"], result["tested"], lang.fmt_assignment(result["counterexample"], order or []))
    if verdict == "FALSE":
        if "counterexample" in result:
            return "FALSE (%s)" % (result.get("why") or "e.g. " + lang.fmt_assignment(result["counterexample"],
                                                                                         order or []))
        return "FALSE: left side %s, right side %s" % (lang.fmt_value(result["left"]), lang.fmt_value(result["right"]))
    if verdict in ("MALFORMED", "ILL-TYPED", "UNREADABLE", "UNKNOWN", "UNDEFINED"):
        text = "%s: %s" % (verdict, result.get("why", ""))
        if "at" in result and result["at"] >= 0:
            text += " at %s" % where(result["at"])
        return text
    if verdict in ("AGREES", "AGREES-AFTER", "DIFFERS", "NO-REFERENCE", "READ-AFTER"):
        unit = UNITS.get(ref.PROPERTY_DIMENSIONS.get(result.get("property")), "")
        if "mixture" in result:
            text = "fractions add up to %.4f" % result["total"]
        else:
            def quantity(x):
                return ("%.5g %s" % (x, unit)).strip()

            text = "; ".join(quantity(x) for x in result["values"])
            detail = result.get("detail", [])
            if len(detail) == 1:
                text += " | reference %s %s, ratio %.5g" % (detail[0][2], quantity(detail[0][0]), detail[0][1])
            elif detail:
                text += " | reference values " + "; ".join(quantity(d[0]) for d in detail)
                text += " | ratios " + ", ".join("%.5g" % d[1] for d in detail)
        if result.get("changes"):
            text += " | read with: " + "; ".join(result["changes"])
        return "%s: %s" % (verdict, text)
    return verdict


def render(toks, statement):
    result = statement.result
    if "tree" in result:
        return lang.show(result["tree"])
    if "clauses" in result:
        order = []
        return "[ " + " ; ".join(" or ".join(lang.show(t, order) for t in clause)
                                 for clause in result["clauses"]) + " ]"
    return lang.show_raw(lang.inner_tokens(toks, statement.group))


def errata(facts):
    """Every defect of the source: (kind, positions, description, key). The
    key is the position of the first copy of the statement concerned, under
    which `brdecode.authors.ORIGIN` says what the authors' text has."""
    toks, out = facts["tokens"], []
    for defect in facts["bracket_defects"]:
        out.append(("brackets", [defect["at"]],
                    "%d closing brackets missing before this word; the entry opened at %s is left open"
                    % (defect["missing"], where(defect["opened"])), None))
    if facts["bad_digits"]:
        words = Counter(toks[i].word for i in facts["bad_digits"])
        out.append(("digits", facts["bad_digits"],
                    "digits outside 0-3 in a base-4 message: %s"
                    % ", ".join("%s (%d times)" % kv for kv in sorted(words.items())), None))
    grouped = OrderedDict()                    # (kind, record) -> lines read under one hypothesis
    for result, group in facts["distinct"]:
        places = [s.start for s in group]
        first = group[0]
        key = where(first.start)
        text = render(toks, first)
        context = thing_label(first.context)
        prefix = (context + ": ") if context else ""
        verdict = result["verdict"]
        for index, note in result.get("notes", []):
            if note.startswith("digit outside") or "supplied" in note:
                continue                        # listed under "digits" and "brackets"
            copies = [s.start + (index - first.start) for s in group]
            out.append(("syntax", copies, prefix + note, key))
        if verdict in ("FALSE", "TRUE-POSITIVE", "MALFORMED", "ILL-TYPED", "UNREADABLE", "DIFFERS"):
            line = prefix + text[:150] + " -- " + verdict_text(result)
            if result.get("repairs"):
                line += " | repair: " + " / ".join(result["repairs"][:3])
            for note in result.get("diagnosis", []):
                line += " | " + note
            for repair in digit_repair_text(result, 1):
                line += " | one digit would restore agreement: " + repair
            out.append(({"FALSE": "false", "TRUE-POSITIVE": "restricted", "MALFORMED": "malformed",
                         "ILL-TYPED": "ill-typed", "UNREADABLE": "unreadable", "DIFFERS": "differs"}[verdict],
                        places, line, key))
        for kind in result.get("change_kinds", []):
            if kind in ("plus", "unit"):
                row = grouped.setdefault((kind, first.context[:1]), {"places": [], "lines": [], "words": 0})
                row["places"].append(places)
                row["lines"].append(("atmosphere " if len(first.context) > 1 else "") + label(result["property"])
                                    + ("" if result["relation"] == "=" else " " + result["relation"]))
                row["words"] += binary_adds(result["tree"])
            elif verdict in ("AGREES-AFTER", "READ-AFTER"):
                out.append((kind, places, prefix + text[:110] + " -- " + verdict_text(result), key))
    for (kind, context), row in grouped.items():
        copies = len(row["places"][0])
        spans = ["%s to %s" % (where(row["places"][0][c]), where(row["places"][-1][c]))
                 for c in range(copies) if all(len(p) > c for p in row["places"])]
        what = ("'add' where 'mul' is required in %d lines (%d words in each copy)" % (len(row["lines"]), row["words"])
                if kind == "plus" else "T_Pl (Planck temperature) where t_Pl (Planck time) is required in %d lines"
                % len(row["lines"]))
        out.append((kind, [row["places"][0][c] for c in range(copies)],
                    "%s: %s: %s; lines from %s" % (thing_label(context), what, ", ".join(row["lines"]),
                                                   " and from ".join(spans)), None))
    for problem in facts["bounds"]:
        out.append(("bounds", list(problem["at"]),
                    "%s: %s is at most %.6g and at least %.6g: the two bounds exclude each other"
                    % (thing_label(problem["context"]), label(problem["property"]), problem["upper"],
                       problem["lower"]), None))
    for problem in facts["orbits"]:
        out.append(("names", [problem["at"]], "%s is said to be orbited by %s (%s): %s"
                    % (label(problem["primary"]), label(problem["satellite"]), problem["satellite"],
                       problem["why"]), None))
    for entry in facts["nuclides"]:
        if entry.get("problem") and not entry["problem"].endswith("(nearest)"):
            out.append(("nuclide", [entry["at"]],
                        "%s: written as %d protons, %d neutrons, %d electrons; mass %.5f u; %s"
                        % (label(entry["word"]), entry["protons"], entry["neutrons"], entry["electrons"],
                           entry.get("mass_u", float("nan")), entry["problem"]), where(entry["at"])))
    for entry in facts["molecules"]:
        if entry["problem"]:
            out.append(("molecule", [entry["at"]], "%s: %s" % (label(entry["word"]), entry["problem"]), None))
    for entry in facts["kepler"]:
        if entry["problem"]:
            out.append(("kepler", list(entry["at"]),
                        "%s: stated period %.5g s, but %.5g s follows from the stated semi-major axis and "
                        "masses (ratio %.4g); the stated period would need a semi-major axis of %.5g m"
                        % (label(entry["body"]), entry["period"], entry["expected"], entry["ratio"],
                           entry["axis_for_period"]), where(entry["at"][1])))
    for pair in facts["near_copies"]:
        for offset, a, b in pair["words"]:
            out.append(("copies", [pair["first"][0] + offset, pair["second"][0] + offset],
                        "%s: the copies of the entry differ: %s in the first, %s in the second"
                        % (label(pair["heading"]), a, b), where(pair["first"][0] + offset)))
    return out


def origin_entry(kind, key):
    """The name under which a defect is filed in ``brdecode.authors``:
    ("ORIGIN", name), ("ORIGIN_OF_KIND", kind) or None."""
    for name in ("%s:%s" % (kind, key), key):
        if name in authors.ORIGIN:
            return ("ORIGIN", name)
    if kind in authors.ORIGIN_OF_KIND:
        return ("ORIGIN_OF_KIND", kind)
    return None


def origin_of(kind, key):
    """(page or None, origin, what the authors' decoded text has) or None."""
    entry = origin_entry(kind, key)
    if entry is None:
        return None
    if entry[0] == "ORIGIN":
        return authors.ORIGIN[entry[1]]
    return (None,) + authors.ORIGIN_OF_KIND[entry[1]]


ERRATA_TITLES = OrderedDict([
    ("brackets", "Missing brackets"),
    ("digits", "Digits that do not exist in base 4"),
    ("syntax", "Irregular forms accepted by the tolerant grammar"),
    ("malformed", "Statements that cannot be parsed"),
    ("false", "False statements"),
    ("restricted", "Identities that hold for positive numbers only"),
    ("ill-typed", "Statements whose two sides cannot be compared"),
    ("unreadable", "Statements without a value"),
    ("plus", "'add' written where 'mul' is required"),
    ("sign", "Exponents of ten with the wrong sign"),
    ("unit", "Wrong unit"),
    ("si", "Figures left in SI units"),
    ("bounds", "Bounds that exclude each other"),
    ("names", "Names"),
    ("nuclide", "Nuclides"),
    ("molecule", "Molecules"),
    ("kepler", "Periods that contradict the third law of Kepler"),
    ("copies", "Copies that differ"),
    ("differs", "Values that differ from the reference"),
])


def report(facts=None):
    facts = facts or analyse()
    toks, sts = facts["tokens"], facts["statements"]
    line = "=" * 110
    print(line + "\nTHE BUSCH-REDDICK TEST MESSAGE (arXiv:0911.3976)\n" + line)
    balance = facts["balance"]
    print("words: %d of 8 digits (%d digits); distinct words: %d"
          % (len(toks), 8 * len(toks), len(facts["vocabulary"])))
    print("word classes by first digit: " + ", ".join("%s: %d" % kv for kv in sorted(facts["word_classes"].items())))
    print("brackets: %d opening, %d closing; last word at depth 0: %s; depth at the end: %d"
          % (balance["open"], balance["close"], where(balance["last_balanced"]), balance["final_depth"]))
    print("top-level items: %d (%d distinct); statements: %d (%d distinct)"
          % (len(facts["top"]), len(facts["distinct_items"]), len(sts), len(facts["distinct"])))
    copies = Counter(len(v) for v in facts["distinct_items"].values())
    print("copies per distinct item: " + ", ".join("%d items sent %s" % (n, "once" if k == 1 else "%d times" % k)
                                                   for k, n in sorted(copies.items())))

    print("\n" + line + "\nKEY\n" + line)
    for table, title in ((lang.STRUCTURE, "structure"), (lang.RELATIONS, "relations"), (lang.OPERATORS, "operators")):
        print(title + ":")
        for word, meaning in table.items():
            print("   %s  %-12s %5d times" % (word, meaning, facts["vocabulary"][word]))
    print("numbers: 1ddddddd is the base-4 integer ddddddd, 2ddddddd its negative;")
    print("         A radix-point B is A + B / 4^7 (B always has seven digits)")
    print("variables: 30dddddd (%d distinct); names: 31dddddd (%d distinct)"
          % (sum(1 for w in facts["vocabulary"] if w[:2] == "30"),
             sum(1 for w in facts["vocabulary"] if w[:2] == "31")))
    print("names:")
    for word, (short, meaning, kind) in lang.NAMES.items():
        print("   %s  %-18s %-9s %4d  %s" % (word, short, kind, facts["used"].get(word, 0), meaning))
    unknown = sorted(w for w in facts["used"] if w not in lang.NAMES)
    print("names without a reading: %s" % (", ".join(unknown) or "none"))

    print("\n" + line + "\nSTATEMENTS (each distinct statement once, with the positions of its copies)\n" + line)
    current = None
    for number, (result, group) in enumerate(facts["distinct"], 1):
        first = group[0]
        if first.context != current and first.context:
            print("\n   --- %s ---" % thing_label(first.context))
        current = first.context
        order = []
        if "tree" in result:
            text = lang.show(result["tree"], order)
        elif "clauses" in result:
            text = "[ " + " ; ".join(" or ".join(lang.show(t, order) for t in clause)
                                     for clause in result["clauses"]) + " ]"
        else:
            text = lang.show_raw(lang.inner_tokens(toks, first.group))
        print("%4d  %s  x%d  %s" % (number, where(first.start), len(group), text))
        verdict = verdict_text(result, order)
        if result["verdict"] == "DEFINITION":
            verdict = "DEFINITION"
        elif result["verdict"] == "FACT":
            verdict = "FACT"
        print("        -> " + verdict)
        for repair in result.get("repairs", [])[:4]:
            print("           repair: " + repair)
        if "repaired" in result:
            print("           after the repair: %s -> %s" % (lang.show(result["repaired_tree"]),
                                                             verdict_text(result["repaired"])))
        for index, note in result.get("notes", []):
            print("           note: %s at %s" % (note, where(index)))
        for note in result.get("diagnosis", []):
            print("           " + note)
        for repair in digit_repair_text(result, 3):
            print("           one digit would restore agreement: " + repair)
        if "mixture" in result:
            print("           " + ", ".join("%s %.6g" % ("rest" if k is None else _species(k), v)
                                            for k, v in result["mixture"].items()))
            for species, stated, expected in result.get("compared", []):
                print("           %-6s stated %.6g, reference %.6g, ratio %.3f"
                      % (_species(species), stated, expected, stated / expected))

    print("\n" + line + "\nTOTALS\n" + line)
    print("all statements:      " + ", ".join("%s %d" % kv for kv in sorted(facts["verdicts"].items())))
    print("distinct statements: " + ", ".join("%s %d" % kv for kv in sorted(facts["distinct_verdicts"].items())))

    print("\n" + line + "\nDEFECTS OF THE SOURCE\n" + line)
    listed = errata(facts)
    counts = Counter()
    for kind, title in ERRATA_TITLES.items():
        rows = [row for row in listed if row[0] == kind]
        if not rows:
            continue
        print("\n%s (%d)" % (title, len(rows)))
        for _, places, description, key in rows:
            shown = ", ".join(where(p) for p in places[:6]) + (", ..." if len(places) > 6 else "")
            print("   [%s] %s" % (shown, description))
            origin = origin_of(kind, key)
            if origin is not None:
                counts[origin[1]] += 1
                print("        authors' text%s: %s  [%s]" % ("" if origin[0] is None else ", page %d" % origin[0],
                                                             origin[2], origin[1]))
            else:
                counts["not compared"] += 1
    print("\norigin of the %d defects listed: %s"
          % (len(listed), ", ".join("%s %d" % kv for kv in sorted(counts.items()))))
    print("(encoding: the authors' decoded text is right or different; text: it has the same defect; both: it has")
    print(" one defect and the digits add another; design: the form is the authors' intention)")

    print("\n" + line + "\nTHE THIRD LAW OF KEPLER, FROM THE FIGURES OF THE MESSAGE AFTER THE CORRECTIONS ABOVE\n" + line)
    for entry in facts["kepler"]:
        print("   %-9s around %-8s a = %.5g m, period %.5g s, third law %.5g s, ratio %.5g%s"
              % (label(entry["body"]), label(entry["primary"]), entry["axis"], entry["period"], entry["expected"],
                 entry["ratio"], "   <- contradiction" if entry["problem"] else ""))

    print("\n" + line + "\nCOMPARISON WITH THE AUTHORS' KEY (arXiv:0911.3976, Supplementary Material 2)\n" + line)
    used_words = set(facts["vocabulary"])
    absent = sorted(w for w in used_words if w[0] in "03" and w[:2] != "30" and w not in authors.KEY)
    unused = [w for w in authors.KEY if w not in used_words]
    print("words in the key: %d; key words never used in the message: %s"
          % (len(authors.KEY), ", ".join(unused) or "none"))
    print("words of the message that the key does not list: %s" % (", ".join(absent) or "none"))
    print("%-10s %-32s %s" % ("word", "authors' key", "reading from the digits alone"))
    agree = 0
    for word, symbol in authors.KEY.items():
        mine = short_name(word)
        same = authors.agrees(word, mine)
        if word in lang.NAMES:
            mine += " (%s)" % lang.NAMES[word][1]
        mark = "" if same else "   <- DIFFERS"
        if word in authors.FROM_THE_KEY:
            mine, mark = "none", "   <- taken from the key: " + authors.FROM_THE_KEY[word]
        elif word in authors.DIFFERS_FROM_THE_KEY:
            mark = "   <- differs: " + authors.DIFFERS_FROM_THE_KEY[word]
        else:
            agree += same
        print("%-10s %-32s %s%s" % (word, symbol, mine, mark))
    print("readings from the digits that agree with the key: %d of %d; taken from the key: %d; different: %d"
          % (agree, len(authors.KEY), len(authors.FROM_THE_KEY), len(authors.DIFFERS_FROM_THE_KEY)))
    print("the word 31002013, read as h-bar and as h:")
    for statement, as_hbar, as_h in facts["planck_constant"]:
        ratio = ""
        if as_h["verdict"] == "FALSE" and "left" in as_h:
            ratio = ", sides in the ratio %.4f" % abs(complex(as_h["right"]) / complex(as_h["left"]))
        print("   %s  %s -> with h-bar: %s; with h: %s%s" % (where(statement.start), render(toks, statement),
                                                              as_hbar["verdict"], as_h["verdict"], ratio))
    for word, shown in authors.KEY_NUMBER_EXAMPLES:
        value = lang.Token(0, word)
        number = -value.value if value.negative else value.value
        remark = "   <- the figure is missing" if shown in "+-" else (
            "" if int(shown) == number else "   <- the example is wrong")
        print("   example of the key: %s is given as %s; by the rule of the message it is %+d%s"
              % (word, shown, number, remark))
    print("differences between the authors' decoded text and the digits that no check of the digits can find:")
    for place, page, description in authors.ONLY_BY_COMPARISON:
        print("   [%s; text page %d] %s" % (place or "not in the digits", page, description))

    print("\n" + line + "\nNAMES USED BUT NEVER DEFINED\n" + line)
    for word, count in sorted(facts["used"].items()):
        kind = lang.NAMES.get(word, ("", "", "?"))[2]
        if word not in facts["defined"] and kind not in ("property",):
            print("   %s  %-10s %-9s used %d times" % (word, label(word), kind, count))


def _species(key):
    if isinstance(key, tuple):
        return "(" + " or ".join(label(k) for k in key) + ")"
    return label(key)


def main():
    report()


if __name__ == "__main__":
    main()
