"""The language of the Busch-Reddick SETI test message (arXiv:0911.3976, 2009).

The message is a stream of 14,245 words of eight base-4 digits. This module
holds everything that depends only on the language, not on physics:

1. words: the first digit of a word is its class (0 structure and operators,
   1 and 2 numbers, 3 variables and names);
2. the bracket structure of the stream and its division into statements;
3. a strict grammar for one statement, and a tolerant one that accepts the
   irregular forms found in the source and records each use;
4. evaluation: exact fractions where possible, complex numbers, dimensions;
5. the checks for statements without physics: arithmetic, identities with
   variables (tested on a finite domain), assumptions and conclusions;
6. a search for one-word repairs of false or malformed statements.

The reading of the words (``STRUCTURE``, ``RELATIONS``, ``OPERATORS``, ``NAMES``)
was worked out from the stream before the authors' key was read; see
docs/method.md for what the key then confirmed or changed.

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
import cmath
import itertools
import math
from collections import OrderedDict
from fractions import Fraction

from . import corpus
from . import reference as ref

# ----------------------------------------------------------------------------
# 1. Words
# ----------------------------------------------------------------------------
OPEN, CLOSE, COMMA, POINT, OR = "00000000", "00010000", "00020000", "01020000", "01222210"
STRUCTURE = OrderedDict([
    (OPEN, "("), (CLOSE, ")"), (COMMA, ","), (POINT, "radix point"), (OR, "or"),
])
RELATIONS = OrderedDict([
    ("01000001", "="), ("01000100", "!="), ("01001001", ">="), ("01001010", "<="),
    ("01111110", ":="),
])
OPERATORS = OrderedDict([
    ("01001000", "add"), ("01010000", "mul"), ("01100000", "sub"), ("01000200", "div"),
    ("01000002", "pow"), ("01000030", "im"),
])
ARITY = {"add": (2, None), "mul": (2, 2), "sub": (2, 2), "div": (2, 2), "pow": (2, 2), "im": (1, 1)}
INFIX = {"add": "+", "mul": "*", "sub": "-", "div": "/", "pow": "^"}
FRACTION_DIGITS = 7
ULP = Fraction(1, 4 ** FRACTION_DIGITS)       # one unit in the last place of a fraction word
VARIABLE_LETTERS = "xyabcdfghkmnpqrstuvw"


class Token(object):
    __slots__ = ("index", "word", "kind", "text", "value", "negative", "bad")

    def __init__(self, index, word):
        self.index, self.word = index, word
        self.value, self.negative, self.bad = None, False, False
        if word in STRUCTURE:
            self.kind = {OPEN: "(", CLOSE: ")", COMMA: ",", POINT: "point", OR: "or"}[word]
            self.text = self.kind
        elif word in RELATIONS:
            self.kind, self.text = "rel", RELATIONS[word]
        elif word in OPERATORS:
            self.kind, self.text = "op", OPERATORS[word]
        elif word[0] in "12":
            self.kind, self.text = "num", word
            self.negative = word[0] == "2"
            self.bad = any(c not in "0123" for c in word[1:])
            self.value = 0
            for digit in word[1:]:
                self.value = self.value * 4 + int(digit)
        elif word[0] == "3" and word[1] in "01":
            self.kind, self.text = ("var" if word[1] == "0" else "name"), word
        else:
            self.kind, self.text = "unknown", word


def tokens():
    return [Token(i, w) for i, w in enumerate(corpus.words())]


def where(index):
    return "p%d.%d.%d" % corpus.position(index)


# ----------------------------------------------------------------------------
# 2. Bracket structure
# ----------------------------------------------------------------------------
class Group(object):
    """A bracketed stretch of the stream. ``start`` is the token number of its
    opening bracket and ``stop`` the number of the token that ends it: its
    closing bracket, or the next token when the closing bracket is missing."""
    __slots__ = ("start", "stop", "items", "call", "closed")

    def __init__(self, start, call):
        self.start, self.stop, self.items, self.call, self.closed = start, None, [], call, True


def build_tree(toks):
    """Top-level groups and the list of bracket defects.

    One repair rule is applied. Inside the argument list of an operator, two
    arguments are always separated by a comma. Where an opening bracket follows
    a complete argument directly, the argument list has lost its closing
    bracket; every group still open is closed at that point. (What follows in
    both places is a kind of statement that occurs only at the top level.)"""
    top, stack, defects = [], [], []
    for n, tok in enumerate(toks):
        if tok.kind == "(":
            prev = toks[n - 1] if n else None
            if stack and stack[-1].call and prev is not None and prev.kind in ("num", "name", "var", ")"):
                defects.append({"at": n, "missing": len(stack), "opened": stack[0].start})
                while stack:
                    group = stack.pop()
                    group.stop, group.closed = n, False
            group = Group(n, prev is not None and prev.kind == "op")
            (stack[-1].items if stack else top).append(group)
            stack.append(group)
        elif tok.kind == ")":
            if not stack:
                defects.append({"at": n, "missing": -1, "opened": None})
                continue
            stack.pop().stop = n
        elif stack:
            stack[-1].items.append(tok)
        else:
            defects.append({"at": n, "missing": 0, "opened": None})
    if stack:
        defects.append({"at": len(toks), "missing": len(stack), "opened": stack[0].start})
        while stack:
            group = stack.pop()
            group.stop, group.closed = len(toks), False
    return top, defects


def raw_balance(toks):
    """Bracket counts and the depth profile of the stream as printed."""
    depth, lowest, last_zero = 0, 0, -1
    for n, tok in enumerate(toks):
        depth += (tok.kind == "(") - (tok.kind == ")")
        lowest = min(lowest, depth)
        if depth == 0:
            last_zero = n
    return {"open": sum(t.kind == "(" for t in toks), "close": sum(t.kind == ")" for t in toks),
            "final_depth": depth, "lowest_depth": lowest, "last_balanced": last_zero}


def _is_block(group):
    return (any(isinstance(x, Group) for x in group.items)
            and all(isinstance(x, Group) or x.kind == "or" for x in group.items))


def _is_record(group):
    """( NAME = ( (...) (...) ... ) ): a name defined by a list of statements."""
    items = group.items
    return (len(items) == 3 and not isinstance(items[0], Group) and items[0].kind == "name"
            and not isinstance(items[1], Group) and items[1].kind == "rel" and items[1].text == "="
            and isinstance(items[2], Group) and _is_block(items[2]))


class Statement(object):
    """One unit that receives a verdict.

    kind     "simple" (one relation), "block" (assumptions and conclusions) or
             "member" (a line of a record)
    context  the names of the enclosing records, outermost first
    item     number of the top-level item the statement belongs to"""
    __slots__ = ("kind", "group", "context", "item", "result")

    def __init__(self, kind, group, context, item):
        self.kind, self.group, self.context, self.item, self.result = kind, group, context, item, None

    @property
    def start(self):
        return self.group.start

    @property
    def stop(self):
        return self.group.stop


def statements(top):
    out = []

    def members(group, context, item):
        context = context + (group.items[0].word,)
        for child in group.items[2].items:
            if not isinstance(child, Group):
                continue
            if _is_record(child):
                members(child, context, item)
            else:
                out.append(Statement("member", child, context, item))

    for number, group in enumerate(top):
        if _is_record(group):
            members(group, (), number)
        else:
            out.append(Statement("block" if _is_block(group) else "simple", group, (), number))
    return out


# ----------------------------------------------------------------------------
# 3. Grammar of one statement
# ----------------------------------------------------------------------------
class ParseError(Exception):
    def __init__(self, message, index):
        Exception.__init__(self, message)
        self.message, self.index = message, index


class Parser(object):
    """Recursive descent over the tokens between the brackets of a statement.

        statement := NAME                          a property stated without a value
                   | NAME ( expr , ... )           a relation to other names
                   | expr [ REL expr ]
        expr      := number | NAME | VARIABLE
                   | OPERATOR ( expr , ... )
                   | ( expr , expr ... )           a list of values
                   | ( expr or expr ... )          alternatives
        number    := NUMBER [ point NUMBER ]

    With ``tolerant`` set, six irregular forms found in the source are also
    accepted, and each use is recorded in ``notes``."""

    def __init__(self, toks, tolerant=False):
        self.toks, self.i, self.tolerant, self.notes = toks, 0, tolerant, []

    def peek(self, ahead=0):
        j = self.i + ahead
        return self.toks[j] if j < len(self.toks) else None

    def kind(self, ahead=0):
        tok = self.peek(ahead)
        return tok.kind if tok is not None else "end"

    def fail(self, message):
        tok = self.peek()
        raise ParseError(message, tok.index if tok is not None else self.toks[-1].index)

    def expect(self, kind):
        if self.kind() != kind:
            self.fail("%r expected, found %s" % (kind, self.kind()))
        self.i += 1

    def note(self, text, index):
        if not self.tolerant:
            raise ParseError(text, index)
        self.notes.append((index, text))

    def statement(self):
        if not self.toks:
            raise ParseError("empty statement", -1)
        first = self.peek()
        if first.kind == "name" and len(self.toks) == 1:
            return ("flag", first.word)
        if first.kind == "name" and self.kind(1) == "(":
            self.i += 2
            args = [self.expr()]
            while self.kind() == ",":
                self.i += 1
                args.append(self.expr())
            self.expect(")")
            if self.kind() != "end":
                self.fail("words after the end of the statement")
            return ("fact", first.word, args)
        left = self.expr()
        if self.kind() == "end":
            return ("expr", left)
        if self.kind() != "rel":
            self.fail("relation expected, found %s" % self.kind())
        relation = self.peek().text
        self.i += 1
        right = self.expr()
        if self.kind() != "end":
            self.fail("words after the right-hand side (%s)" % self.kind())
        return ("rel", relation, left, right)

    def expr(self):
        left = self.operand()
        while self.kind() == "op" and self.peek().text != "im":
            tok = self.peek()
            self.note("operator written between its operands", tok.index)
            self.i += 1
            left = ("call", tok.text, [left, self.operand()], tok.index)
        return left

    def operand(self):
        tok = self.peek()
        if tok is None:
            self.fail("operand expected, found the end of the statement")
        if tok.kind == "rel" and tok.text in (">=", "<=") and self.kind(1) == "num":
            self.note("relation word used as a prefix (at least / at most)", tok.index)
            self.i += 1
            return ("bound", tok.text, self.number())
        if tok.kind == "num":
            return self.number()
        if tok.kind in ("name", "var"):
            self.i += 1
            return (tok.kind, tok.word, tok.index)
        if tok.kind == "op":
            self.i += 1
            self.expect("(")
            args = [self.expr()]
            while self.kind() == ",":
                self.i += 1
                args.append(self.expr())
            self.expect(")")
            low, high = ARITY[tok.text]
            if len(args) < low or (high is not None and len(args) > high):
                raise ParseError("%s with %d argument%s" % (tok.text, len(args), "" if len(args) == 1 else "s"),
                                 tok.index)
            return ("call", tok.text, args, tok.index)
        if tok.kind == "(":
            self.i += 1
            parts, joiner = [self.expr()], None
            while self.kind() in (",", "or"):
                if joiner not in (None, self.kind()):
                    self.fail("comma and 'or' mixed in one list")
                joiner = self.kind()
                self.i += 1
                parts.append(self.expr())
            self.expect(")")
            if joiner is None:
                return parts[0]
            return ("alt" if joiner == "or" else "seq", parts)
        self.fail("operand expected, found %s" % tok.kind)

    def number(self):
        tok = self.peek()
        self.i += 1
        if tok.bad:
            self.note("digit outside 0-3 in %s" % tok.word, tok.index)
        value, exact, known = Fraction(tok.value), True, True
        point = self.peek()
        if point is not None and point.kind == "op" and point.text == "im" and self.kind(1) == "num":
            self.note("the word for the imaginary unit stands where the radix point is expected", point.index)
        elif point is None or point.kind != "point":
            return ("num", -value if tok.negative else value, exact, tok.index, known, tok.negative)
        self.i += 1
        fraction = self.peek()
        if fraction is not None and fraction.kind == "num":
            if fraction.negative:
                self.note("fraction word %s carries the class digit of negative numbers" % fraction.word,
                          fraction.index)
            if fraction.bad:
                self.note("digit outside 0-3 in %s" % fraction.word, fraction.index)
            value += Fraction(fraction.value, 4 ** FRACTION_DIGITS)
            exact = False
        elif fraction is not None and fraction.kind == "name":
            self.note("a name stands where the fraction digits are expected", fraction.index)
            known = False
        else:
            self.fail("fraction digits expected after the radix point")
        self.i += 1
        return ("num", -value if tok.negative else value, exact, tok.index, known, tok.negative)


def parse(toks):
    """(tree, notes, error). Strict first; tolerant if the strict grammar fails."""
    try:
        return Parser(toks).statement(), [], None
    except ParseError as strict:
        try:
            parser = Parser(toks, tolerant=True)
            return parser.statement(), parser.notes, None
        except ParseError as error:
            return None, [], error if error.index >= 0 else strict


def walk(node):
    """Every node of a tree, the root first."""
    yield node
    kind = node[0]
    if kind == "call":
        for arg in node[2]:
            for sub in walk(arg):
                yield sub
    elif kind in ("alt", "seq"):
        for part in node[1]:
            for sub in walk(part):
                yield sub
    elif kind == "bound":
        for sub in walk(node[2]):
            yield sub
    elif kind == "rel":
        for side in node[2:4]:
            for sub in walk(side):
                yield sub
    elif kind == "fact":
        for arg in node[2]:
            for sub in walk(arg):
                yield sub
    elif kind == "expr":
        for sub in walk(node[1]):
            yield sub


def variables_of(node):
    seen = []
    for sub in walk(node):
        if sub[0] == "var" and sub[1] not in seen:
            seen.append(sub[1])
    return seen


def names_of(node):
    return [sub[1] for sub in walk(node) if sub[0] == "name"]


# ----------------------------------------------------------------------------
# 4. Values
# ----------------------------------------------------------------------------
class Undefined(Exception):
    """Division by zero and the like."""


class IllTyped(Exception):
    """Operands of the wrong kind or of different dimensions."""


class Unknown(Exception):
    """A word without a value."""


class Quantity(object):
    """A number (Fraction, float or complex) with a dimension vector."""
    __slots__ = ("v", "d")

    def __init__(self, v, d=ref.PLAIN):
        self.v, self.d = v, d


class Formal(object):
    """A formal sum of named things: {name: coefficient}. The key None holds a
    bare number added to the sum (the unnamed rest of a mixture)."""
    __slots__ = ("terms",)

    def __init__(self, terms):
        self.terms = terms


class Property(object):
    """A property name used inside an expression ('the mass of this body')."""
    __slots__ = ("name",)

    def __init__(self, name):
        self.name = name


class Mixture(object):
    """property x formal sum: 'the mass, made up of ...'."""
    __slots__ = ("property", "formal")

    def __init__(self, prop, formal):
        self.property, self.formal = prop, formal


def _float(x):
    if not isinstance(x, Fraction):
        return x
    try:
        return float(x)
    except OverflowError:
        raise Undefined("overflow")


def _add(a, b):
    if isinstance(a, Fraction) and isinstance(b, Fraction):
        return a + b
    return _float(a) + _float(b)


def _mul(a, b):
    if isinstance(a, Fraction) and isinstance(b, Fraction):
        return a * b
    return _float(a) * _float(b)


def _div(a, b):
    if b == 0:
        raise Undefined("division by zero")
    if isinstance(a, Fraction) and isinstance(b, Fraction):
        return a / b
    return _float(a) / _float(b)


def _pow(base, exponent):
    if isinstance(base, Fraction) and isinstance(exponent, Fraction) and exponent.denominator == 1:
        if base == 0 and exponent < 0:
            raise Undefined("zero to a negative power")
        size = max(abs(base.numerator), base.denominator).bit_length() * abs(int(exponent))
        if size <= 4096:                      # exact while the result stays small
            return base ** int(exponent)
    b, x = _float(base), _float(exponent)
    if b == 0:
        if isinstance(x, complex) or x <= 0:
            raise Undefined("zero to a non-positive power")
        return 0.0
    try:
        if isinstance(b, complex) or isinstance(x, complex) or b < 0:
            return cmath.exp(x * cmath.log(b))
        return math.pow(b, x)
    except (OverflowError, ValueError):
        raise Undefined("overflow")


def _scale(d, factor):
    return tuple(x * factor for x in d)


class Evaluator(object):
    """Evaluates a tree. The optional arguments are the hypotheses under which
    a defective statement is read again:

    plus_for_times  every two-argument ``add`` is read as ``mul``
    flip            numbers (by token index) whose sign is reversed
    replace_names   {name: other name}
    replace_numbers {token index: Fraction}
    offsets         {token index: Fraction} added to a number (error analysis)"""

    def __init__(self, names=None, variables=None, offsets=None, plus_for_times=False,
                 flip=(), replace_names=None, replace_numbers=None):
        self.names = names or {}
        self.variables = variables or {}
        self.offsets = offsets or {}
        self.plus_for_times = plus_for_times
        self.flip = frozenset(flip)
        self.replace_names = replace_names or {}
        self.replace_numbers = replace_numbers or {}

    def ev(self, node):
        kind = node[0]
        if kind == "num":
            if not node[4]:
                raise Unknown("number without fraction digits")
            value = self.replace_numbers.get(node[3], node[1])
            if node[3] in self.flip:
                value = -value
            return Quantity(value + self.offsets.get(node[3], 0))
        if kind == "var":
            if node[1] not in self.variables:
                raise Unknown("free variable")
            return Quantity(self.variables[node[1]])
        if kind == "name":
            name = self.replace_names.get(node[1], node[1])
            if name not in self.names:
                raise Unknown("name %s has no value" % name)
            return self.names[name]
        if kind == "bound":
            return self.ev(node[2])
        if kind == "alt":
            parts = [self.ev(p) for p in node[1]]
            if all(isinstance(p, Formal) and len(p.terms) == 1 and list(p.terms.values()) == [1] for p in parts):
                return Formal({tuple(list(p.terms)[0] for p in parts): 1})
            return ("alt", parts)
        if kind == "seq":
            return ("seq", [self.ev(p) for p in node[1]])
        if kind == "call":
            op = node[1]
            if self.plus_for_times and op == "add" and len(node[2]) == 2:
                op = "mul"
            return getattr(self, "_" + op)([self.ev(a) for a in node[2]])
        raise IllTyped("cannot evaluate %s" % kind)

    @staticmethod
    def _quantities(args, what):
        for a in args:
            if not isinstance(a, Quantity):
                raise IllTyped("%s of something that is not a number" % what)
        return args

    def _add(self, args):
        if any(isinstance(a, Formal) for a in args):
            total = {}
            for a in args:
                if isinstance(a, Formal):
                    for key, coefficient in a.terms.items():
                        total[key] = _add(total.get(key, Fraction(0)), coefficient)
                elif isinstance(a, Quantity) and a.d == ref.PLAIN:
                    total[None] = _add(total.get(None, Fraction(0)), a.v)
                else:
                    raise IllTyped("sum of a formula and a dimensional quantity")
            return Formal(total)
        self._quantities(args, "sum")
        if any(a.d != args[0].d for a in args):
            raise IllTyped("sum of quantities of different dimensions")
        total = args[0].v
        for a in args[1:]:
            total = _add(total, a.v)
        return Quantity(total, args[0].d)

    def _mul(self, args):
        a, b = args
        if isinstance(a, Quantity) and isinstance(b, Quantity):
            return Quantity(_mul(a.v, b.v), tuple(x + y for x, y in zip(a.d, b.d)))
        for number, other in ((a, b), (b, a)):
            if isinstance(number, Quantity) and number.d == ref.PLAIN and isinstance(other, Formal):
                return Formal({k: _mul(number.v, c) for k, c in other.terms.items()})
        if isinstance(a, Property) and isinstance(b, Formal):
            return Mixture(a.name, b)
        raise IllTyped("product of things that cannot be multiplied")

    def _sub(self, args):
        a, b = self._quantities(args, "difference")
        if a.d != b.d:
            raise IllTyped("difference of quantities of different dimensions")
        return Quantity(_add(a.v, _mul(Fraction(-1), b.v)), a.d)

    def _div(self, args):
        a, b = self._quantities(args, "quotient")
        return Quantity(_div(a.v, b.v), tuple(x - y for x, y in zip(a.d, b.d)))

    def _pow(self, args):
        a, b = self._quantities(args, "power")
        if b.d != ref.PLAIN:
            raise IllTyped("exponent with a dimension")
        if a.d == ref.PLAIN:
            return Quantity(_pow(a.v, b.v), ref.PLAIN)
        if not isinstance(b.v, Fraction):
            raise IllTyped("dimensional quantity raised to a power that is not rational")
        return Quantity(_pow(a.v, b.v), _scale(a.d, b.v))

    def _im(self, args):
        (a,) = self._quantities(args, "imaginary part")
        return Quantity(_float(a.v) * 1j, a.d)


def inexact_numbers(node):
    return [sub[3] for sub in walk(node) if sub[0] == "num" and not sub[2]]


def compare(relation, left, right, tolerance, floor=0.0):
    """Does ``left relation right`` hold? ``tolerance`` and ``floor`` are
    absolute; rounding in floating point is allowed for with 1e-9 relative."""
    if isinstance(left, Fraction) and isinstance(right, Fraction) and tolerance == 0:
        return {"=": left == right, ":=": left == right, "!=": left != right,
                ">=": left >= right, "<=": left <= right}[relation]
    a, b = complex(_float(left)), complex(_float(right))
    slack = tolerance + floor + 1e-9 * max(abs(a), abs(b))
    if relation in ("=", ":="):
        return abs(a - b) <= slack
    if relation == "!=":
        return abs(a - b) > slack
    if abs(a.imag) > slack or abs(b.imag) > slack:
        raise IllTyped("order relation between complex numbers")
    return a.real - b.real >= -slack if relation == ">=" else a.real - b.real <= slack


def relation_holds(tree, make, extra_relative=0.0, floor=0.0):
    """Truth of a relation node, with the tolerance that its numerals allow.

    A numeral with a fraction word is exact to one unit in its last place. The
    tolerance is the sum of the changes that this uncertainty produces in the
    difference of the two sides. ``make(offsets)`` returns an Evaluator.
    ``floor`` is an absolute allowance for sides that should be exactly zero
    but are computed in floating point; it is used only where all values are
    of order one (statements with variables)."""
    _, relation, left, right = tree
    evaluator = make({})
    a, b = evaluator.ev(left), evaluator.ev(right)
    if not (isinstance(a, Quantity) and isinstance(b, Quantity)):
        raise IllTyped("relation between things that are not numbers")
    if a.d != b.d:
        raise IllTyped("the two sides have different dimensions")
    tolerance = 0.0
    base = complex(_float(a.v)) - complex(_float(b.v))
    for index in set(inexact_numbers(left) + inexact_numbers(right)):
        shifted = make({index: ULP})
        try:
            other = complex(_float(shifted.ev(left).v)) - complex(_float(shifted.ev(right).v))
        except Undefined:
            continue
        tolerance += abs(other - base)
    tolerance += extra_relative * max(abs(complex(_float(a.v))), abs(complex(_float(b.v))))
    return compare(relation, a.v, b.v, tolerance, floor), a, b, tolerance


# ----------------------------------------------------------------------------
# 5. Statements without names: arithmetic, identities, assumptions
# ----------------------------------------------------------------------------
DOMAIN = [Fraction(n) for n in (1, 2, 3, 5)] + [Fraction(1, 2), Fraction(3, 2),
                                                 Fraction(-1), Fraction(-2), Fraction(-1, 2), Fraction(0)]
FLOOR = 1e-9


def assignments(variables):
    for values in itertools.product(DOMAIN, repeat=len(variables)):
        yield dict(zip(variables, values))


def check_identity(tree, names):
    """A relation with free variables is a claim about all numbers. It is
    tested on every assignment from DOMAIN; assignments for which a side is
    undefined are left out."""
    variables = variables_of(tree)
    tested, failures = 0, []
    for assignment in assignments(variables):
        try:
            holds = relation_holds(tree, lambda offsets, a=assignment: Evaluator(names, a, offsets),
                                   floor=FLOOR)[0]
        except Undefined:
            continue
        tested += 1
        if not holds:
            failures.append(assignment)
    if not tested:
        return {"verdict": "UNDEFINED", "tested": 0}
    if not failures:
        return {"verdict": "TRUE", "tested": tested}
    positive = [f for f in failures if all(v > 0 for v in f.values())]
    if positive:
        return {"verdict": "FALSE", "tested": tested, "counterexample": positive[0], "failures": len(failures)}
    return {"verdict": "TRUE-POSITIVE", "tested": tested, "counterexample": failures[0], "failures": len(failures)}


def check_block(clauses, names):
    """A block: assumptions, then conclusions.

    ( v := e )            v is given the value e (in order; v may be given again)
    ( e := e' )           a condition, when the left side is not a variable
    ( v = e ) or ( v = e' ) with v not yet given: the possible values of v
    anything else         a conclusion, checked for every possible value

    Free variables range over DOMAIN. If conditions are stated, the listed
    values must be the only numbers of DOMAIN that satisfy them."""
    program, conditions, alternatives, conclusions, given = [], [], None, [], set()
    for clause in clauses:
        if len(clause) == 1 and clause[0][1] == ":=" and clause[0][2][0] == "var":
            program.append(("let", clause[0][2][1], clause[0][3]))
            given.add(clause[0][2][1])
        elif len(clause) == 1 and clause[0][1] == ":=":
            conditions.append(clause[0])
        elif all(c[1] == "=" and c[2][0] == "var" and c[2][1] not in given for c in clause) and alternatives is None:
            alternatives = [(c[2][1], c[3]) for c in clause]
        elif len(clause) == 1:
            program.append(("check", clause[0]))
        else:
            return {"verdict": "UNREADABLE", "why": "alternatives that do not give a value to a variable"}
    bound = set(given) | set(v for v, _ in (alternatives or []))
    every = []
    for clause in clauses:
        for tree in clause:
            for v in variables_of(tree):
                if v not in every:
                    every.append(v)
    free = [v for v in every if v not in bound]
    tested, failed = 0, None
    for assignment in assignments(free):
        for choice in (alternatives or [None]):
            env = dict(assignment)
            try:
                if choice is not None:
                    env[choice[0]] = Evaluator(names, env).ev(choice[1]).v
                ok = True
                for step in program:
                    if step[0] == "let":
                        env[step[1]] = Evaluator(names, env).ev(step[2]).v
                    else:
                        ok = ok and relation_holds(step[1], lambda o, e=dict(env): Evaluator(names, e, o),
                                                   floor=FLOOR)[0]
                for condition in conditions:
                    ok = ok and relation_holds(condition, lambda o, e=dict(env): Evaluator(names, e, o),
                                               floor=FLOOR)[0]
            except Undefined:
                continue
            tested += 1
            if not ok and failed is None:
                failed = dict(env)
    result = {"tested": tested, "kind": "block"}
    if not tested:
        result["verdict"] = "UNDEFINED"
        return result
    if failed is not None:
        result.update(verdict="FALSE", counterexample=failed)
        return result
    if conditions and alternatives and not free:
        variable = alternatives[0][0]
        listed = [complex(_float(Evaluator(names, {}).ev(e).v)) for _, e in alternatives]
        for candidate in DOMAIN:
            env = {variable: candidate}
            try:
                satisfied = all(relation_holds(c, lambda o, e=env: Evaluator(names, e, o), floor=FLOOR)[0]
                                for c in conditions)
            except Undefined:
                continue
            if satisfied and not any(abs(complex(candidate) - x) < 1e-9 for x in listed):
                result.update(verdict="FALSE", counterexample=env, why="a solution is not listed")
                return result
    result["verdict"] = "TRUE"
    return result


# ----------------------------------------------------------------------------
# 6. Rendering
# ----------------------------------------------------------------------------
def base4(value):
    """A Fraction in base 4, as the message writes it: seven digits after the
    point when there is a fraction, none otherwise."""
    if value < 0:
        return "-" + base4(-value)
    whole, part = divmod(value, 1)
    digits = ""
    whole = int(whole)
    while whole:
        digits = "0123"[whole % 4] + digits
        whole //= 4
    digits = digits or "0"
    if part:
        frac = ""
        for _ in range(FRACTION_DIGITS):
            part *= 4
            frac += "0123"[int(part)]
            part -= int(part)
        digits += "." + frac
    return digits


def base4_float(x):
    """A float in base 4, cut after seven fraction digits and always written
    with them."""
    text = base4(Fraction(int(abs(x) * 4 ** FRACTION_DIGITS), 4 ** FRACTION_DIGITS))
    return ("-" if x < 0 else "") + (text if "." in text else text + ".0000000")


def label(word):
    entry = NAMES.get(word)
    return entry[0] if entry else "<%s>" % word


def letter(word, order):
    if word not in order:
        order.append(word)
    return VARIABLE_LETTERS[order.index(word) % len(VARIABLE_LETTERS)]


def show(node, order=None):
    """A tree in ordinary notation. Numerals keep their base-4 digits."""
    order = [] if order is None else order
    kind = node[0]
    if kind == "num":
        if not node[4]:
            return base4(abs(node[1])) + ".<name>"
        return ("-" if node[5] else "") + base4(abs(node[1]))       # node[5]: "minus zero" keeps its sign
    if kind == "var":
        return letter(node[1], order)
    if kind == "name":
        return label(node[1])
    if kind == "bound":
        return ("at least " if node[1] == ">=" else "at most ") + show(node[2], order)
    if kind == "alt":
        return "(" + " or ".join(show(p, order) for p in node[1]) + ")"
    if kind == "seq":
        return "(" + ", ".join(show(p, order) for p in node[1]) + ")"
    if kind == "call":
        return "%s(%s)" % (node[1], ", ".join(show(a, order) for a in node[2]))
    if kind == "rel":
        return "%s %s %s" % (show(node[2], order), node[1], show(node[3], order))
    if kind == "fact":
        return "%s: %s" % (label(node[1]), ", ".join(show(a, order) for a in node[2]))
    if kind == "flag":
        return label(node[1])
    if kind == "expr":
        return show(node[1], order)
    return "?"


PLAIN_LEVEL = {"add": 1, "sub": 1, "mul": 2, "div": 2, "im": 2, "pow": 3}
PLAIN_SIGN = {"add": " + ", "sub": " - ", "mul": " × ", "div": " / "}
PLAIN_RELATION = {"=": "=", "!=": "≠", ">=": "≥", "<=": "≤", ":=": ":="}


def decimal(value):
    """A number of the message in decimal, to six significant figures."""
    return "%d" % int(value) if value == int(value) else "%.6g" % float(value)


def plain(node, order=None, need=0, exponent=False, grouped=False):
    """A tree in ordinary infix notation with decimal numerals, for readers:
    add(2, mul(x, 10)) with base-4 numerals becomes 2 + x × 4. ``need`` is the
    binding strength below which a sub-expression gets brackets. ``grouped``
    keeps the brackets of a sum inside a sum and of a product inside a product;
    it is used for the statements that are about those brackets."""
    order = [] if order is None else order
    kind = node[0]
    if kind == "num":
        if not node[4]:
            return decimal(abs(node[1])) + ".<name>"
        text = ("-" if node[5] else "") + decimal(abs(node[1]))
        return "(%s)" % text if node[5] and need and not exponent else text
    if kind == "var":
        return letter(node[1], order)
    if kind == "name":
        return label(node[1])
    if kind == "bound":
        return ("at least " if node[1] == ">=" else "at most ") + plain(node[2], order, need)
    if kind == "alt":
        return "(" + " or ".join(plain(p, order) for p in node[1]) + ")"
    if kind == "seq":
        return "(" + ", ".join(plain(p, order) for p in node[1]) + ")"
    if kind == "call":
        name, args = node[1], node[2]
        level = PLAIN_LEVEL.get(name, 9)
        if name == "im" and len(args) == 1:
            text = "i·" + plain(args[0], order, 3)
        elif name == "pow" and len(args) == 2:
            text = plain(args[0], order, 4) + "^" + plain(args[1], order, 4, True)
        elif name in PLAIN_SIGN and len(args) >= 2:
            tighter = level + (1 if grouped or name in ("sub", "div") else 0)
            text = PLAIN_SIGN[name].join([plain(args[0], order, tighter if grouped else level, False, grouped)]
                                         + [plain(a, order, tighter, False, grouped) for a in args[1:]])
        else:                                                   # an operator with the wrong number of arguments
            text, level = "%s(%s)" % (name, ", ".join(plain(a, order) for a in args)), 9
        return "(%s)" % text if level < need else text
    if kind == "rel":
        left, right = plain(node[2], order), plain(node[3], order)
        if left == right:                                       # x + y + z = (x + y) + z must not read as x = x
            left, right = plain(node[2], order, grouped=True), plain(node[3], order, grouped=True)
        return "%s %s %s" % (left, PLAIN_RELATION[node[1]], right)
    if kind == "fact":
        return "%s: %s" % (label(node[1]), ", ".join(plain(a, order) for a in node[2]))
    if kind == "flag":
        return label(node[1])
    if kind == "expr":
        return plain(node[1], order)
    return "?"


def show_raw(toks):
    """Tokens as they stand, for statements that cannot be parsed."""
    out, after_point = [], False
    for tok in toks:
        if tok.kind == "num" and after_point:
            out.append(tok.word[1:])                            # a fraction word keeps its seven digits
        elif tok.kind == "num":
            out.append(("-" if tok.negative else "") + (tok.word[1:].lstrip("0") or "0"))
        elif tok.kind == "name":
            out.append(label(tok.word))
        elif tok.kind == "var":
            out.append("v" + tok.word[2:])
        elif tok.kind == "point":
            out.append(".")
        else:
            out.append(tok.text)
        after_point = tok.kind == "point"
    return " ".join(out)


def fmt_value(value):
    if isinstance(value, Fraction):
        return str(value) if value.denominator == 1 else "%s (%.7g)" % (value, float(value))
    if isinstance(value, complex):
        small = 1e-12 * max(1.0, abs(value))                    # rounding residue of exp and pow
        real, imag = [0.0 if abs(part) < small else part for part in (value.real, value.imag)]
        if not imag:
            return "%.7g" % real
        return "%.7gi" % imag if not real else "%.7g%+.7gi" % (real, imag)
    return "%.7g" % value


def fmt_assignment(assignment, order):
    return ", ".join("%s = %s" % (letter(k, order), v) for k, v in assignment.items())


# ----------------------------------------------------------------------------
# 7. The names (class 3, second digit 1)
# ----------------------------------------------------------------------------
# word -> (label, meaning, kind). Kinds: number, constant, particle, property,
# nuclide, molecule, body.
NAMES = OrderedDict()


def _names():
    def add(word, short, meaning, kind):
        NAMES[word] = (short, meaning, kind)

    add("31000001", "e", "base of the natural logarithms", "number")
    add("31000002", "pi", "ratio of circumference to diameter", "number")
    add("31002000", "alpha", "fine-structure constant", "constant")
    add("31002001", "mp/me", "proton-to-electron mass ratio", "constant")
    add("31002002", "alpha_G", "gravitational coupling constant G me^2 / (hbar c)", "constant")
    add("31002003", "m_e", "mass of the electron", "constant")
    add("31002010", "m_p", "mass of the proton", "constant")
    add("31002011", "m_n", "mass of the neutron", "constant")
    add("31002012", "m_Pl", "Planck mass", "constant")
    add("31002013", "hbar", "reduced Planck constant", "constant")
    add("31002020", "c", "speed of light", "constant")
    add("31002021", "G", "constant of gravitation", "constant")
    add("31002022", "q_e", "charge of the electron (taken as the positive unit)", "constant")
    add("31002023", "hbar'", "reduced Planck constant, under a second name", "constant")
    add("31002030", "eps0", "electric constant", "constant")
    add("31002031", "l_Pl", "Planck length", "constant")
    add("31002032", "q_Pl", "Planck charge", "constant")
    add("31002033", "E_Pl", "Planck energy", "constant")
    add("31002100", "T_Pl", "Planck temperature", "constant")
    add("31002101", "k_B", "Boltzmann constant", "constant")
    add("31002102", "P_Pl", "Planck power", "constant")
    add("31002103", "t_Pl", "Planck time", "constant")
    add("31003001", "proton", "proton", "particle")
    add("31003002", "neutron", "neutron", "particle")
    add("31003003", "electron", "electron", "particle")
    add("31003010", "mass", "mass", "property")
    add("31003011", "charge", "electric charge", "property")
    add("31003012", "radius", "radius", "property")
    add("31003013", "atomic-radius", "radius of the atom (Bohr radius for hydrogen)", "property")
    add("31003020", "ionisation-energy", "ionisation energy", "property")
    add("31003021", "binding-energy", "binding energy of the nucleus", "property")
    add("31003022", "spectral-lines", "wavelengths of spectral lines", "property")
    add("31003023", "temperature", "temperature", "property")
    add("31003030", "luminosity", "luminosity", "property")
    add("31003031", "age", "age", "property")
    add("31003032", "orbited-by", "bodies in orbit around it", "property")
    add("31003033", "semi-major-axis", "semi-major axis of the orbit", "property")
    add("31003100", "eccentricity", "eccentricity of the orbit", "property")
    add("31003101", "orbital-period", "orbital period", "property")
    add("31003102", "rotation-period", "rotation period", "property")
    add("31003103", "orbits", "body around which it orbits", "property")
    add("31003110", "atmosphere", "atmosphere", "property")
    add("31003111", "flag-1", "stated of the third planet only, without a value", "property")
    add("31003112", "flag-2", "stated of the third planet only, without a value", "property")
    for word, (symbol, protons, neutrons) in ref.NUCLIDE_WORDS.items():
        add(word, symbol, "nuclide %s" % symbol, "nuclide")
    for word, (formula, meaning) in ref.MOLECULE_WORDS.items():
        add(word, formula, meaning, "molecule")
    for word, (short, meaning) in ref.BODY_WORDS.items():
        add(word, short, meaning, "body")


_names()


def name_values():
    """The value of each name that has one."""
    values = {}
    for word, (value, dimension) in ref.CONSTANT_VALUES.items():
        values[word] = Quantity(value, dimension)
    for word, entry in NAMES.items():
        if entry[2] in ("particle", "nuclide", "molecule"):
            values[word] = Formal({word: Fraction(1)})
        elif entry[2] == "property":
            values[word] = Property(word)
    return values


# ----------------------------------------------------------------------------
# 8. Judging one statement
# ----------------------------------------------------------------------------
PHYSICAL_TOLERANCE = 5e-4      # relative; reference values of 2018 against a message of 2009


def inner_tokens(toks, group):
    return toks[group.start + 1:group.stop]


def _physical(tree):
    return any(NAMES.get(n, ("", "", ""))[2] == "constant" for n in names_of(tree))


def judge_simple(tree, values):
    """A top-level relation: arithmetic, an identity, or a statement about
    named constants."""
    if tree[0] != "rel":
        return {"verdict": "DEFINITION"}
    if variables_of(tree):
        return check_identity(tree, values)
    extra = PHYSICAL_TOLERANCE if _physical(tree) else 0.0
    try:
        holds, a, b, tolerance = relation_holds(tree, lambda offsets: Evaluator(values, {}, offsets), extra)
    except IllTyped as error:
        return {"verdict": "ILL-TYPED", "why": str(error)}
    except Unknown as error:
        return {"verdict": "UNKNOWN", "why": str(error)}
    except Undefined as error:
        return {"verdict": "UNDEFINED", "why": str(error)}
    result = {"verdict": "TRUE" if holds else "FALSE", "left": a.v, "right": b.v, "tolerance": tolerance,
              "physical": bool(extra)}
    if a.d != ref.PLAIN:
        result["dimension"] = a.d
    return result


def split_clauses(toks, group):
    """The clauses of a block: lists of trees; 'or' joins neighbours."""
    clauses, notes, join = [], [], False
    for item in group.items:
        if not isinstance(item, Group):
            join = True
            continue
        tree, more, error = parse(inner_tokens(toks, item))
        if error is not None:
            return None, notes, error
        notes.extend(more)
        if tree[0] != "rel":
            return None, notes, ParseError("a clause of a block is not a relation", item.start)
        if join and clauses:
            clauses[-1].append(tree)
        else:
            clauses.append([tree])
        join = False
    return clauses, notes, None


def judge(toks, statement, values):
    """Parse and judge a simple statement or a block. The lines of records are
    judged in check.py, against the reference tables."""
    group = statement.group
    if statement.kind == "block":
        clauses, notes, error = split_clauses(toks, group)
        if error is not None:
            return {"verdict": "MALFORMED", "why": error.message, "at": error.index, "notes": notes}
        result = check_block(clauses, values)
        result.update(notes=notes, clauses=clauses)
        return result
    tree, notes, error = parse(inner_tokens(toks, group))
    if error is not None:
        return {"verdict": "MALFORMED", "why": error.message, "at": error.index, "notes": notes}
    result = judge_simple(tree, values)
    result.update(tree=tree, notes=notes)
    return result


# ----------------------------------------------------------------------------
# 9. Repairs
# ----------------------------------------------------------------------------
def _judge_words(words, first_index, values):
    toks = [Token(first_index + i, w) for i, w in enumerate(words)]
    top, defects = build_tree(toks)
    if defects or len(top) != 1 or top[0].start != 0 or top[0].stop != len(toks) - 1 or _is_record(top[0]):
        return None
    return judge(toks, statements(top)[0], values)


def bracket_moves(words, first_index, lo=1, hi=None):
    """Every way of moving one closing bracket of words[lo:hi] to another place
    in the same stretch: (description, new words)."""
    hi = len(words) - 1 if hi is None else hi
    for i in range(lo, hi):
        if words[i] != CLOSE:
            continue
        without = words[:i] + words[i + 1:]
        for j in range(lo, hi):
            candidate = without[:j] + [CLOSE] + without[j:]
            if candidate != words:
                yield ("closing bracket moved from %s to before %s"
                       % (where(first_index + i), where(first_index + (j if j < i else j + 1))), candidate)


def _parses_strictly(words, first_index):
    toks = [Token(first_index + i, w) for i, w in enumerate(words)]
    top, defects = build_tree(toks)
    if defects or len(top) != 1 or top[0].start != 0 or top[0].stop != len(toks) - 1:
        return False
    try:
        Parser(toks[1:-1]).statement()
        return True
    except ParseError:
        return False


def repairs(toks, statement, values, limit=8):
    """Small changes that turn a false or malformed statement into a true one.
    A repair must parse with the strict grammar. Tried, in this order:

    1. one operator word replaced by another;
    2. every occurrence of one operator word replaced by another;
    3. one digit of one number word changed (the class digit included);
    4. one closing bracket moved, in each clause that does not parse."""
    words = [t.word for t in toks[statement.start:statement.stop + 1]]
    first = statement.start
    found = []
    operator_words = [w for w, name in OPERATORS.items() if name != "im"]

    tried = set()

    def accept(candidate, description):
        key = tuple(candidate)
        if key in tried:
            return
        tried.add(key)
        result = _judge_words(candidate, first, values)
        if result is not None and result["verdict"] == "TRUE" and not result.get("notes"):
            found.append(description)

    tree = parse(inner_tokens(toks, statement.group))[0] if statement.kind == "simple" else None

    for i, word in enumerate(words):
        if word in operator_words:
            for other in operator_words:
                if other != word:
                    accept(words[:i] + [other] + words[i + 1:],
                           "%s for %s at %s" % (OPERATORS[other], OPERATORS[word], where(first + i)))
    if found:
        return found[:limit]
    for word in operator_words:
        if words.count(word) > 1:
            for other in operator_words:
                if other != word:
                    accept([other if w == word else w for w in words],
                           "%s for every %s (%d places)" % (OPERATORS[other], OPERATORS[word], words.count(word)))
    if found:
        return found[:limit]
    if tree is not None and not _physical(tree):
        for i, word in enumerate(words):
            if word[0] not in "12":
                continue
            for position in range(len(word)):
                for digit in ("12" if position == 0 else "0123"):
                    if digit != word[position]:
                        changed = word[:position] + digit + word[position + 1:]
                        accept(words[:i] + [changed] + words[i + 1:],
                               "%s for %s at %s" % (changed, word, where(first + i)))
        if found:
            return found[:limit]
    # bracket moves, clause by clause
    spans = []
    if statement.kind == "block":
        for item in statement.group.items:
            if isinstance(item, Group) and parse(inner_tokens(toks, item))[2] is not None:
                spans.append((item.start - first, item.stop - first))
    elif parse(inner_tokens(toks, statement.group))[2] is not None:
        spans.append((0, len(words) - 1))
    options = []
    for lo, hi in spans:
        clause = words[lo:hi + 1]
        good = [(d, c) for d, c in bracket_moves(clause, first + lo) if _parses_strictly(c, first + lo)]
        options.append((lo, hi, good[:12]))
    if options and all(good for _, _, good in options):
        for combination in itertools.product(*[good for _, _, good in options]):
            candidate, descriptions = list(words), []
            for (lo, hi, _), (description, clause) in zip(options, combination):
                candidate[lo:hi + 1] = clause
                descriptions.append(description)
            accept(candidate, "; ".join(descriptions))
            if len(found) >= limit:
                break
    return found[:limit]
