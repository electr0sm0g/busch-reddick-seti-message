"""How much of the key of the Busch-Reddick message is forced by its digits?
Five tests that use the stream of digits and two assumptions: words are classed
by their first digit (0 for signs, 1 and 2 for numbers, 3 for names and
variables), and the fraction part of a number has seven digits. They settle
fourteen words: the brackets, the separator, the radix point, four relations
and six operators. The names are outside their reach.

Part 1: the word length
-----------------------
The stream is cut into blocks of 1 to 32 digits at every possible offset. For
each cut, the cost of a two-part code is computed: a dictionary of the distinct
blocks (two bits per digit) plus the blocks themselves at their empirical
entropy. The cheapest cut is taken as the word length. (The paper prints the
stream in groups of eight digits, so the layout gives the answer away; the
test shows that the digits give it too.)

Part 2: the brackets
--------------------
Among the twelve most frequent words, every ordered pair (a, b) is tried as
an opening and a closing bracket. A pair is admissible when the depth never
falls below zero; pairs are ranked by the number of times the depth returns
to zero.

Part 3: the kinds of words
--------------------------
For every other word that begins with 0, three counts are taken: how often
the next word is the opening bracket, how often both neighbours are number
words, and how often the enclosing bracket follows a word of the first kind.
Three rules sort the words into prefix operators, the radix point, the
separator of arguments and the words written between two expressions.

Part 4: the numerals and the relations
--------------------------------------
Twenty-four ways of reading a number word (base 4, 5, 8 or 10; most or least
significant digit first; a sign digit, a complement or no sign at all) are
tried with six roles for each word written between two numbers. A reading
survives when each such word has a role that makes true every statement made
of two numbers and that word. Where several roles do, the strongest is kept:
a word that only ever joins equal numbers is read "=", not "<=".

Part 5: the operators
---------------------
Under every surviving reading, each prefix operator is tried in each role of
a menu (eleven binary functions, seven unary ones) on the statements that
contain no name and no variable. The source contains false statements (see
`brdecode.check`), so the criterion is the number of true statements, not
their unanimity.

The module imports `brdecode.language` only to print positions and to
say, after each test, whether its result is the reading used there.

Run:  python -m brdecode blind

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
import cmath
import itertools
import math
from collections import Counter, OrderedDict
from fractions import Fraction

from . import corpus
from . import language as lang

MAX_LENGTH = 32
FRACTION_DIGITS = 7

RELATION_ROLES = OrderedDict([
    ("=", lambda a, b: a == b), ("!=", lambda a, b: a != b), ("<", lambda a, b: a < b),
    (">", lambda a, b: a > b), ("<=", lambda a, b: a <= b), (">=", lambda a, b: a >= b),
])
BINARY_ROLES = ("add", "sub", "rsub", "mul", "div", "rdiv", "pow", "rpow", "max", "min", "mod")
UNARY_ROLES = ("identity", "negative", "reciprocal", "square", "square root", "times i", "times -i")
ROLE_NAME = {"add": "x + y", "sub": "x - y", "rsub": "y - x", "mul": "x * y", "div": "x / y", "rdiv": "y / x",
             "pow": "x ^ y", "rpow": "y ^ x", "max": "max", "min": "min", "mod": "x mod y"}
# the readings of brdecode.language, in the vocabulary of this module
KEY_ROLE = {"add": "add", "mul": "mul", "sub": "sub", "div": "div", "pow": "pow", "im": "times i"}


# ----------------------------------------------------------------------------
# Part 1: word length
# ----------------------------------------------------------------------------
def code_length(stream, length, offset):
    """(bits, blocks, distinct blocks) of the two-part code for one cut."""
    blocks = [stream[i:i + length] for i in range(offset, len(stream) - length + 1, length)]
    counts = Counter(blocks)
    total = float(len(blocks))
    entropy = -sum(n / total * math.log(n / total, 2) for n in counts.values())
    return total * entropy + 2.0 * length * len(counts), len(blocks), len(counts)


def word_lengths(stream):
    """For each length, the cheapest offset: (length, offset, bits, blocks, distinct)."""
    table = []
    for length in range(1, MAX_LENGTH + 1):
        best = min((code_length(stream, length, offset) + (offset,)) for offset in range(length))
        table.append((length, best[3], best[0], best[1], best[2]))
    return table


# ----------------------------------------------------------------------------
# Part 2: brackets
# ----------------------------------------------------------------------------
def bracket_pairs(words, candidates=12):
    """(returns to depth zero, opening word, closing word, final depth) for
    every ordered pair of frequent words whose depth never goes negative."""
    frequent = [w for w, _ in Counter(words).most_common(candidates)]
    out = []
    for a, b in itertools.permutations(frequent, 2):
        depth = zeros = 0
        for word in words:
            if word == a:
                depth += 1
            elif word == b:
                depth -= 1
                if depth < 0:
                    break
                zeros += depth == 0
        else:
            out.append((zeros, a, b, depth))
    return sorted(out, reverse=True)


# ----------------------------------------------------------------------------
# Part 3: kinds of words
# ----------------------------------------------------------------------------
def profiles(words, opening, closing):
    """For each word of class 0 other than the brackets: occurrences, how many
    are followed by the opening bracket, how many stand between two number
    words, and the word before the bracket that encloses each occurrence."""
    table, stack = OrderedDict(), []
    for n, word in enumerate(words):
        if word == opening:
            stack.append(words[n - 1] if n else None)
        elif word == closing:
            if stack:
                stack.pop()
        elif word[0] == "0":
            row = table.setdefault(word, {"count": 0, "before_open": 0, "between_numbers": 0, "enclosed_by": Counter()})
            row["count"] += 1
            row["before_open"] += n + 1 < len(words) and words[n + 1] == opening
            row["between_numbers"] += (0 < n < len(words) - 1 and words[n - 1][0] in "12"
                                       and words[n + 1][0] in "12")
            row["enclosed_by"][stack[-1] if stack else None] += 1
    return table


def kinds(table):
    """Sort the words: 'prefix', 'point', 'separator' or 'infix'."""
    prefix = set(w for w, row in table.items() if row["before_open"] >= 0.9 * row["count"])
    out = OrderedDict()
    for word, row in table.items():
        inside = sum(n for before, n in row["enclosed_by"].items() if before in prefix)
        if word in prefix:
            out[word] = "prefix"
        elif row["between_numbers"] >= 0.9 * row["count"]:
            out[word] = "point"
        elif inside >= 0.9 * row["count"]:
            out[word] = "separator"
        else:
            out[word] = "infix"
    return out


# ----------------------------------------------------------------------------
# Closed statements: no name, no variable
# ----------------------------------------------------------------------------
def top_groups(words, opening, closing):
    """The words between each pair of brackets at depth zero, as long as the
    brackets balance."""
    out, depth, start = [], 0, None
    for n, word in enumerate(words):
        if word == opening:
            if depth == 0:
                start = n
            depth += 1
        elif word == closing:
            depth -= 1
            if depth == 0:
                out.append((start, words[start + 1:n]))
    return out


class NoParse(Exception):
    pass


def parse_closed(inner, kind_of, opening, closing):
    """('rel', word, left, right) for  expr INFIX expr  with
    expr := NUMBER [POINT NUMBER] | PREFIX ( expr , ... )."""
    position = [0]

    def peek():
        return inner[position[0]] if position[0] < len(inner) else None

    def take():
        position[0] += 1
        return inner[position[0] - 1]

    def expr():
        word = peek()
        if word is None:
            raise NoParse()
        if word[0] in "12":
            take()
            if peek() is not None and kind_of.get(peek()) == "point":
                take()
                fraction = peek()
                if fraction is None or fraction[0] not in "12":
                    raise NoParse()
                return ("num", word, take())
            return ("num", word, None)
        if kind_of.get(word) == "prefix":
            take()
            if peek() != opening:
                raise NoParse()
            take()
            args = [expr()]
            while peek() is not None and kind_of.get(peek()) == "separator":
                take()
                args.append(expr())
            if peek() != closing:
                raise NoParse()
            take()
            return ("call", word, args)
        raise NoParse()

    left = expr()
    relation = peek()
    if relation is None or kind_of.get(relation) != "infix":
        raise NoParse()
    take()
    right = expr()
    if peek() is not None:
        raise NoParse()
    return ("rel", relation, left, right)


def closed_statements(words, kind_of, opening, closing):
    """The distinct statements without names and variables: (position, tree)."""
    seen, out = set(), []
    for start, inner in top_groups(words, opening, closing):
        key = tuple(inner)
        if key in seen or any(w[0] == "3" for w in inner):
            continue
        seen.add(key)
        try:
            out.append((start, parse_closed(inner, kind_of, opening, closing)))
        except NoParse:
            pass
    return out


def prefix_words(tree):
    if tree[0] == "call":
        return [tree[1]] + [w for arg in tree[2] for w in prefix_words(arg)]
    if tree[0] == "rel":
        return prefix_words(tree[2]) + prefix_words(tree[3])
    return []


# ----------------------------------------------------------------------------
# Part 4: numerals
# ----------------------------------------------------------------------------
READINGS = tuple(itertools.product((4, 5, 8, 10), ("most significant digit first", "least significant digit first"),
                                   ("sign digit", "complement", "no sign")))


def describe_reading(reading):
    return "base %d, %s, %s" % reading


def integer(word, reading):
    """The integer written by one word, or None when a digit does not exist in
    the base."""
    base, order, sign = reading
    digits = word if sign == "no sign" else word[1:]
    if any(int(d) >= base for d in digits):
        return None
    if order == "least significant digit first":
        digits = digits[::-1]
    value = 0
    for digit in digits:
        value = value * base + int(digit)
    if sign == "sign digit" and word[0] == "2":
        return -value
    if sign == "complement" and word[0] == "2":
        return value - base ** len(digits)
    return value


def number(node, reading):
    """(value, exact) of a number node; the fraction word counts in units of
    base^-7."""
    whole = integer(node[1], reading)
    if whole is None:
        raise ArithmeticError("digit outside the base")
    if node[2] is None:
        return Fraction(whole), True
    fraction = integer("1" + node[2][1:], (reading[0], reading[1], "sign digit"))
    if fraction is None:
        raise ArithmeticError("digit outside the base")
    # with a sign digit the fraction takes the sign of the whole part (20000000 is "minus zero")
    sign = -1 if reading[2] == "sign digit" and node[1][0] == "2" else 1
    return whole + sign * Fraction(fraction, reading[0] ** FRACTION_DIGITS), False


# ----------------------------------------------------------------------------
# Part 5: evaluation with a menu of roles
# ----------------------------------------------------------------------------
def _real(z):
    if isinstance(z, Fraction):
        return z
    if abs(z.imag) > 1e-9 * max(1.0, abs(z)):
        raise ArithmeticError("not a real number")
    return z.real


def _complex(z):
    return complex(float(z)) if isinstance(z, Fraction) else z


def binary(role, x, y):
    if role in ("rsub", "rdiv", "rpow"):
        role, x, y = role[1:], y, x
    exact = isinstance(x, Fraction) and isinstance(y, Fraction)
    if role == "add":
        return x + y
    if role == "sub":
        return x - y
    if role == "mul":
        return x * y
    if role == "div":
        return x / y
    if role == "pow":
        if exact and y.denominator == 1 and abs(y) <= 64 and (x != 0 or y > 0):
            return x ** int(y)
        if x == 0:
            if _real(y) > 0:
                return Fraction(0)
            raise ZeroDivisionError()
        return cmath.exp(_complex(y) * cmath.log(_complex(x)))
    if role in ("max", "min"):
        x, y = _real(x), _real(y)
        return max(x, y) if role == "max" else min(x, y)
    if role == "mod":
        x, y = _real(x), _real(y)
        return x - y * math.floor(x / y)
    raise ValueError(role)


def unary(role, x):
    if role == "identity":
        return x
    if role == "negative":
        return -x
    if role == "reciprocal":
        return 1 / x
    if role == "square":
        return x * x
    if role == "square root":
        return cmath.sqrt(_complex(x))
    if role == "times i":
        return 1j * _complex(x)
    if role == "times -i":
        return -1j * _complex(x)
    raise ValueError(role)


def value(node, reading, roles):
    """(value, exact). ``roles`` maps prefix words to roles."""
    if node[0] == "num":
        return number(node, reading)
    args = [value(arg, reading, roles) for arg in node[2]]
    role = roles[node[1]]
    if len(args) == 1 and role in UNARY_ROLES:
        result = unary(role, args[0][0])
    elif len(args) == 2 and role in BINARY_ROLES:
        result = binary(role, args[0][0], args[1][0])
    else:
        raise ArithmeticError("wrong number of arguments")
    return result, isinstance(result, Fraction) and all(exact for _, exact in args)


def holds(tree, reading, roles, relation_role):
    """Is the statement true? Numbers with a fraction word are compared to one
    part in a thousand; anything that cannot be computed counts as false."""
    try:
        (left, left_exact), (right, right_exact) = value(tree[2], reading, roles), value(tree[3], reading, roles)
        if left_exact and right_exact:
            return RELATION_ROLES[relation_role](left, right)
        a, b = _complex(left), _complex(right)
        slack = 1e-3 * max(abs(a), abs(b)) + 1e-9
        if relation_role in ("=", "!="):
            return (abs(a - b) <= slack) == (relation_role == "=")
        a, b = _real(a), _real(b)
        if relation_role in ("<=", ">="):
            return RELATION_ROLES[relation_role](a, b) or abs(a - b) <= slack
        return RELATION_ROLES[relation_role](a, b) and abs(a - b) > slack
    except (ArithmeticError, ValueError, OverflowError):
        return False


# a role on the left is true only where each role on its right is true
IMPLIES = {"=": ("<=", ">="), "<": ("<=", "!="), ">": (">=", "!=")}


def strongest(roles):
    """The roles that are not implied by another role of the list. A word that
    only ever joins equal numbers could mean '=', '<=' or '>=': the strongest
    reading, '=', is the one that says all that the statements show."""
    return [r for r in roles if not any(r in IMPLIES.get(other, ()) for other in roles)]


def relation_roles(statements, reading):
    """For each infix word that stands between two numbers: the strongest of
    the roles under which all its statements are true. None when one word has
    no such role."""
    plain = [tree for _, tree in statements if not prefix_words(tree)]
    out = OrderedDict()
    for word in sorted(set(tree[1] for tree in plain)):
        mine = [tree for tree in plain if tree[1] == word]
        out[word] = strongest([role for role in RELATION_ROLES
                               if all(holds(tree, reading, {}, role) for tree in mine)])
        if not out[word]:
            return None
    return out


def operator_roles(statements, reading, relations):
    """Roles of the prefix words, settled in the order of their first use:
    word -> list of (true statements, statements, role), best first."""
    order = []
    for _, tree in statements:
        for word in prefix_words(tree):
            if word not in order:
                order.append(word)
    settled, scores = {}, OrderedDict()
    for word in order:
        mine = [tree for _, tree in statements
                if word in prefix_words(tree) and tree[1] in relations
                and all(w == word or w in settled for w in prefix_words(tree))]
        arities = set(len(node[2]) for tree in mine for node in _calls(tree) if node[1] == word)
        menu = UNARY_ROLES if arities == {1} else BINARY_ROLES
        rows = []
        for role in menu:
            roles = dict(settled)
            roles[word] = role
            rows.append((sum(holds(tree, reading, roles, relations[tree[1]]) for tree in mine), len(mine), role))
        rows.sort(key=lambda row: -row[0])
        scores[word] = rows
        settled[word] = rows[0][2]
    return settled, scores


def _calls(tree):
    if tree[0] == "call":
        yield tree
        for arg in tree[2]:
            for node in _calls(arg):
                yield node
    elif tree[0] == "rel":
        for side in tree[2:4]:
            for node in _calls(side):
                yield node


def search(statements):
    """Every reading of the numerals that survives Part 4, with its relations,
    its operators and the number of true statements: best first."""
    out = []
    for reading in READINGS:
        relations = relation_roles(statements, reading)
        if relations is None or any(len(roles) != 1 for roles in relations.values()):
            if relations is not None:
                out.append((-1, reading, relations, None, None))
            continue
        relations = OrderedDict((word, roles[0]) for word, roles in relations.items())
        settled, scores = operator_roles(statements, reading, relations)
        usable = [tree for _, tree in statements if tree[1] in relations]
        true = sum(holds(tree, reading, settled, relations[tree[1]]) for tree in usable)
        out.append((true, reading, relations, settled, scores))
    out.sort(key=lambda row: -row[0])
    return out


# ----------------------------------------------------------------------------
# Report
# ----------------------------------------------------------------------------
def analyse():
    words = corpus.words()
    stream = "".join(words)
    lengths = word_lengths(stream)
    pairs = bracket_pairs(words)
    opening, closing = pairs[0][1], pairs[0][2]
    table = profiles(words, opening, closing)
    kind_of = kinds(table)
    statements = closed_statements(words, kind_of, opening, closing)
    return {"words": words, "stream": stream, "lengths": lengths, "pairs": pairs, "opening": opening,
            "closing": closing, "profiles": table, "kinds": kind_of, "statements": statements,
            "search": search(statements)}


def main():
    facts = analyse()
    line = "=" * 110
    print(line + "\nPART 1: THE WORD LENGTH\n" + line)
    digits = sorted(Counter(facts["stream"]).items())
    print("stream: %d digits; digits used: %s" % (len(facts["stream"]), ", ".join("%s x %d" % kv for kv in digits)))
    print("%8s %8s %10s %10s %12s" % ("length", "offset", "blocks", "distinct", "code, bits"))
    best = min(facts["lengths"], key=lambda row: row[2])
    for length, offset, bits, blocks, distinct in facts["lengths"]:
        print("%8d %8d %10d %10d %12.0f%s" % (length, offset, blocks, distinct, bits,
                                             "   <- shortest" if length == best[0] else ""))
    ranked = sorted(facts["lengths"], key=lambda row: row[2])
    print("shortest code: words of %d digits at offset %d (%d words, %d distinct); next best: %d digits, %.0f bits more"
          % (best[0], best[1], best[3], best[4], ranked[1][0], ranked[1][2] - ranked[0][2]))
    classes = Counter(w[0] for w in facts["words"])
    distinct = Counter(w[0] for w in set(facts["words"]))
    print("first digit of the words: " + "; ".join("%s: %d words, %d distinct" % (d, classes[d], distinct[d])
                                                   for d in sorted(classes)))

    print("\n" + line + "\nPART 2: THE BRACKETS\n" + line)
    print("pairs of frequent words whose depth never goes below zero (%d of %d pairs):"
          % (len(facts["pairs"]), 12 * 11))
    for zeros, a, b, depth in facts["pairs"][:6]:
        print("   %s ... %s   returns to depth zero: %4d   depth at the end: %d" % (a, b, zeros, depth))
    words, opening, closing = facts["words"], facts["opening"], facts["closing"]
    last = max(start + len(inner) + 1 for start, inner in top_groups(words, opening, closing))
    print("brackets: %s and %s; %d openings, %d closings; last word at depth zero: %s"
          % (opening, closing, words.count(opening), words.count(closing), lang.where(last)))

    print("\n" + line + "\nPART 3: THE KINDS OF WORDS\n" + line)
    print("%-10s %7s %14s %16s %18s   %s" % ("word", "count", "before bracket", "between numbers",
                                             "inside a prefix's", "kind"))
    for word, row in facts["profiles"].items():
        inside = sum(n for before, n in row["enclosed_by"].items() if facts["kinds"].get(before) == "prefix")
        print("%-10s %7d %14d %16d %18d   %s" % (word, row["count"], row["before_open"], row["between_numbers"],
                                                 inside, facts["kinds"][word]))
    key_kind = {}
    for word in facts["kinds"]:
        key_kind[word] = ("prefix" if word in lang.OPERATORS else "point" if word == lang.POINT
                          else "separator" if word == lang.COMMA else "infix")
    print("the kinds are those of brdecode.language: %s"
          % ("yes" if key_kind == dict(facts["kinds"]) and (opening, closing) == (lang.OPEN, lang.CLOSE) else "NO"))

    print("\n" + line + "\nPART 4: THE NUMERALS AND THE RELATIONS\n" + line)
    statements = facts["statements"]
    plain = [tree for _, tree in statements if not prefix_words(tree)]
    print("statements without names and variables: %d distinct; %d of them are two numbers and one word"
          % (len(statements), len(plain)))
    survivors = [row for row in facts["search"] if row[0] >= 0]
    print("readings of a number word tried: %d; readings under which every relation word has one strongest role: %d"
          % (len(READINGS), len(survivors)))
    for word in sorted(set(tree[1] for tree in plain)):
        mine = [(start, tree) for start, tree in statements if not prefix_words(tree) and tree[1] == word]
        print("   %s  in %2d statements, first at %s" % (word, len(mine), lang.where(mine[0][0])))

    print("\n" + line + "\nPART 5: THE OPERATORS\n" + line)
    for true, reading, relations, settled, scores in survivors:
        print("%3d of %d true   %s" % (true, len(statements), describe_reading(reading)))
    true, reading, relations, settled, scores = survivors[0]
    runner_up = survivors[1][0] if len(survivors) > 1 else 0
    print("\nbest reading: %s; unique: %s" % (describe_reading(reading), "yes" if true > runner_up else "NO"))
    print("relations:")
    for word, role in relations.items():
        print("   %s  %-3s  <- brdecode.language: %s" % (word, role, lang.RELATIONS.get(word)))
    print("operators (true statements / statements that use the word, for each role):")
    for word, rows in scores.items():
        print("   %s" % word)
        for count, total, role in rows[:4]:
            mark = "   <- brdecode.language" if KEY_ROLE.get(lang.OPERATORS.get(word)) == role else ""
            print("      %3d / %-3d  %-12s%s" % (count, total, ROLE_NAME.get(role, role), mark))
        unique = len(rows) < 2 or rows[0][0] > rows[1][0]
        print("      best: %s; unique: %s; it is the meaning in brdecode.language: %s"
              % (ROLE_NAME.get(rows[0][2], rows[0][2]), "yes" if unique else "NO",
                 "yes" if KEY_ROLE.get(lang.OPERATORS.get(word)) == rows[0][2] else "NO"))
    false = [(start, tree) for start, tree in statements
             if tree[1] in relations and not holds(tree, reading, settled, relations[tree[1]])]
    print("statements that stay false under the best key: %d, at %s"
          % (len(false), ", ".join(lang.where(start) for start, _ in false) or "-"))
    print("\nNot settled by these tests: the words %s (they never stand between two numbers)."
          % ", ".join(sorted(w for w, k in facts["kinds"].items() if k == "infix" and w not in relations)))


if __name__ == "__main__":
    main()
