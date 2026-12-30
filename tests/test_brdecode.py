"""Regression tests: the results quoted in the README and in docs/ are asserted here.

Run from the repository root:  python -m unittest discover -s tests -v

The digits of the message are not distributed with the repository. Until
``python -m brdecode extract`` has written them to data/, the tests that need
them are skipped, and the others (the reader of the PDF, the language) run.

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
import contextlib
import hashlib
import io
import os
import shutil
import sys
import tempfile
import unittest
import zlib
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from collections import Counter  # noqa: E402
from fractions import Fraction  # noqa: E402

from brdecode import __main__ as command_line  # noqa: E402
from brdecode import authors, blind, check, corpus, extract, language, solutions  # noqa: E402

needs_message = unittest.skipUnless(corpus.available(),
                                    "the digits are not in data/: run python -m brdecode extract")
RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results")


def printed(function, *args):
    """What a function prints."""
    with contextlib.redirect_stdout(io.StringIO()) as out:
        function(*args)
    return out.getvalue()


def published(name):
    with io.open(os.path.join(RESULTS, name), encoding="utf-8") as handle:
        return handle.read()


def make_pdf(contents):
    """A PDF 1.3 with a classic cross-reference table and one page per content stream."""
    kids = " ".join("%d 0 R" % (3 + 2 * i) for i in range(len(contents)))
    objects = {1: b"<< /Type /Catalog /Pages 2 0 R >>",
               2: ("<< /Type /Pages /Kids [ %s ] /Count %d >>" % (kids, len(contents))).encode("ascii")}
    for i, content in enumerate(contents):
        packed = zlib.compress(content)
        objects[3 + 2 * i] = ("<< /Type /Page /Parent 2 0 R /Contents %d 0 R >>" % (4 + 2 * i)).encode("ascii")
        objects[4 + 2 * i] = (("<< /Length %d /Filter /FlateDecode >>\nstream\n" % len(packed)).encode("ascii")
                              + packed + b"\nendstream")
    out, offsets = b"%PDF-1.3\n", {}
    for number in sorted(objects):
        offsets[number] = len(out)
        out += ("%d 0 obj\n" % number).encode("ascii") + objects[number] + b"\nendobj\n"
    table = len(out)
    out += ("xref\n0 %d\n" % (len(objects) + 1)).encode("ascii") + b"0000000000 65535 f \n"
    for number in sorted(objects):
        out += ("%010d 00000 n \n" % offsets[number]).encode("ascii")
    return out + ("trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n"
                  % (len(objects) + 1, table)).encode("ascii")


def piece(x, y, text):
    """One string shown at (x, y), written as on the pages of the paper."""
    return ("q 0.24 0 0 0.24 %s %s cm BT 50 0 0 50 0 0 Tm /F2.0 1 Tf (%s) Tj ET Q\n" % (x, y, text)).encode("ascii")


TITLE = b"q 0.24 0 0 0.24 175.2 708.96 cm BT 50 0 0 50 0 0 Tm /F1.0 1 Tf [ (S) -4 (u) 3 (pplement \\(3\\)) ] TJ ET Q\n"


class ExtractTest(unittest.TestCase):
    """The reader of the PDF, tried on files made here: it needs neither the paper nor the digits."""

    def test_lines_of_a_page(self):
        first = "00000000 10000000 01000001 10000000 00010000 00000000 10000001"
        second = "01000001 10000001 00010000 00000000 10000002 01000001 20000005"
        content = (TITLE
                   + piece(480.0, 682.08, "00000 10000001 ")                   # pieces out of order,
                   + piece(72, 682.08, "00000000 10000000 01000001 ")          # one ending inside a group
                   + piece(300.5, 682.0801, "10000000 00010000 000")
                   + piece(72, 668.88, second + " "))
        pdf = extract.Pdf(make_pdf([b"", content]))
        pages = pdf.pages()
        self.assertEqual(len(pages), 2)
        self.assertEqual(extract.lines_of(pdf.content(pages[0])), [])
        self.assertEqual(extract.lines_of(pdf.content(pages[1])),
                         [["Supplement", "(3)"], first.split(), second.split()])
        self.assertEqual(extract.digit_lines(pdf.content(pages[1])), [first.split(), second.split()])

    def test_product_of_matrices(self):
        """First m, then n, on a point: tried with matrices that turn and shear, which the pages do not use."""
        def move(m, x, y):
            return m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]
        m, n = (1.0, 2.0, 3.0, 5.0, 7.0, 11.0), (2.0, -1.0, 4.0, 3.0, -5.0, 6.0)
        self.assertEqual(move(extract.multiply(m, n), 13.0, 17.0), move(n, *move(m, 13.0, 17.0)))

    def test_values(self):
        """The forms of a PDF value, those that the paper does not use included."""
        text = (b"<< /A [ 1 -2.5 (a\\(b\\)\\101\\7 (c) \\\r\nd) ] % a comment ] >>\n"
                b" /B <48 65 6> /C 12 0 R /D true >> 7")
        value, end = extract.read_value(text, 0)
        self.assertEqual(text[end:], b" 7")
        self.assertEqual(value["A"], [1, -2.5, b"a(b)A\x07 (c) d"])
        self.assertEqual(value["B"], b"He\x60")
        self.assertEqual((sorted(value), value["C"].number), (["A", "B", "C", "D"], 12))

    def test_layout_and_digest_are_checked(self):
        counter, contents = [0], []

        def line(y):
            counter[0] += 7
            return piece(72, y, " ".join("1%07d" % n for n in range(counter[0] - 7, counter[0])))

        for page in range(1, 79):
            count = 0 if page < 36 else 46 if page == 36 else 21 if page == 78 else 48
            contents.append((TITLE if page == 36 else b"") + b"".join(line(690 - 13.2 * i) for i in range(count)))
        data = make_pdf(contents)
        by_page = extract.message(data)
        self.assertEqual(sorted(by_page), list(range(36, 79)))
        self.assertEqual(sum(len(lines) for lines in by_page.values()), 2035)
        groups, digest = extract.digest(by_page)
        self.assertEqual(groups, extract.GROUPS)
        self.assertNotEqual(digest, extract.MESSAGE_SHA256)
        target = os.path.join(tempfile.mkdtemp(), "message.txt")
        with self.assertRaises(extract.PdfError):                              # not the message: nothing is written
            extract.write(data, path=target, say=lambda text: None)
        self.assertFalse(os.path.exists(target))
        with self.assertRaises(extract.PdfError):                              # a line that is not seven groups
            extract.message(make_pdf(contents[:40] + [contents[40] + piece(72, 20, "1 2")] + contents[41:]))
        with self.assertRaises(extract.PdfError):
            extract.message(make_pdf(contents[:5]))
        with self.assertRaises(extract.PdfError):
            extract.message(b"<html>not the paper</html>")

    def test_a_damaged_file_gives_a_message(self):
        data = make_pdf([piece(72, 700, "00000000")])
        folder = tempfile.mkdtemp()
        path, said = os.path.join(folder, "damaged.pdf"), io.StringIO()
        damaged = [data[:n] for n in range(0, len(data), 7)]
        damaged += [data[:n] + b"R" + data[n + 1:] for n in range(len(data))]
        try:
            for content in damaged:
                with open(path, "wb") as out:
                    out.write(content)
                with contextlib.redirect_stdout(said):
                    self.assertEqual(extract.main([path]), 1)                  # no exception, and nothing written
        finally:
            shutil.rmtree(folder)
        self.assertIn("extract: PdfError: the file is damaged", said.getvalue())

    def test_fetch_makes_one_request(self):
        data = make_pdf([piece(72, 700, "00000000")])
        handle, path = tempfile.mkstemp(suffix=".pdf")
        with os.fdopen(handle, "wb") as out:
            out.write(data)
        try:
            self.assertEqual(extract.fetch("file://" + path), data)
        finally:
            os.remove(path)
        self.assertTrue(extract.ARXIV_PDF.startswith("https://arxiv.org/pdf/0911.3976"))


@needs_message
class CorpusTest(unittest.TestCase):
    def test_the_file_is_the_one_the_results_were_computed_from(self):
        words = corpus.words()
        self.assertEqual(len(words), extract.GROUPS)
        self.assertEqual(hashlib.sha256(" ".join(words).encode("ascii")).hexdigest(), extract.MESSAGE_SHA256)

    def test_a_changed_file_is_refused(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder)
        with io.open(corpus.path(), encoding="utf-8") as handle:
            text = handle.read()
        for changed in ("", text.replace(" 01000001 ", " 01000100 ", 1), text + "00000000\n"):
            with io.open(os.path.join(folder, corpus.MESSAGE), "w", encoding="utf-8") as handle:
                handle.write(changed)
            # the analysis is kept for the life of the process: start without it
            with mock.patch.object(corpus, "DATA_DIR", folder), mock.patch.dict(check._CACHE, clear=True):
                self.assertRaises(corpus.MissingMessage, corpus.words)
                for command in (["check"], ["blind"], ["all"]):
                    with contextlib.redirect_stdout(io.StringIO()) as out:
                        self.assertEqual(command_line.main(command), 1)
                    self.assertIn("has been changed", out.getvalue())
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    self.assertEqual(solutions.main(["--check"]), 1)
                self.assertIn("has been changed", out.getvalue())

    def test_transcription(self):
        lines, words = corpus.lines(), corpus.words()
        self.assertEqual(len(lines), 2035)                      # 46 + 41 * 48 + 21
        self.assertEqual(46 + 41 * 48 + 21, 2035)
        self.assertTrue(all(len(line.split()) == 7 for line in lines))
        self.assertEqual(len(words), 14245)
        self.assertTrue(all(len(word) == 8 and word.isdigit() for word in words))
        self.assertEqual(8 * len(words), 113960)                # the figure given in the paper
        self.assertEqual(len(set(words)), 394)
        self.assertEqual(Counter(word[0] for word in words), {"0": 10299, "1": 2095, "2": 215, "3": 1636})

    def test_positions(self):
        self.assertEqual(corpus.position(0), (36, 1, 1))
        self.assertEqual(corpus.position(46 * 7 - 1), (36, 46, 7))
        self.assertEqual(corpus.position(46 * 7), (37, 1, 1))
        self.assertEqual(corpus.position(14244), (78, 21, 7))

    def test_digits_outside_the_base(self):
        words = corpus.words()
        odd = [(language.where(i), w) for i, w in enumerate(words) if set(w) - set("0123")]
        self.assertEqual([w for _, w in odd], ["20000005"] * 2 + ["20000006"] * 3 + ["20000005"] * 2 + ["20000006"] * 3)
        self.assertEqual([place for place, _ in odd],
                         ["p46.30.5", "p46.33.3", "p46.36.1", "p46.38.6", "p46.44.2",
                          "p57.9.6", "p57.12.4", "p57.15.2", "p57.17.7", "p57.23.3"])


class LanguageTest(unittest.TestCase):
    @staticmethod
    def statement(text):
        """Tokens of a statement written with the names of the key."""
        table = dict((v, k) for d in (language.STRUCTURE, language.RELATIONS, language.OPERATORS)
                     for k, v in d.items())
        table["."] = language.POINT
        return [language.Token(i, table.get(w, w)) for i, w in enumerate(text.split())]

    def test_numbers(self):
        tree, notes, error = language.parse(self.statement("20000013 . 12000000"))
        self.assertIsNone(error)
        self.assertEqual(tree[1][1], -7.5)                      # 13 in base 4 is 7; .2 is one half
        self.assertEqual(language.base4(tree[1][1]), "-13.2000000")
        self.assertEqual([language.base4_float(x) for x in (16.0, -7.5, 0.0)],
                         ["100.0000000", "-13.2000000", "0.0000000"])

    def test_plain_notation(self):
        """The readings of the README: infix, decimal numerals, brackets only where they are needed."""
        for words, expected in (
                ("add ( 10000002 , mul ( 30111111 , 10000022 ) ) = 20000013", "2 + x × 10 = -7"),
                ("mul ( add ( 30111111 , 30222222 ) , 20000001 ) != sub ( 30111111 , sub ( 30222222 , 10000001 ) )",
                 "(x + y) × (-1) ≠ x - (y - 1)"),
                ("pow ( div ( 30111111 , 10000002 ) , 20000000 . 12000000 ) >= im ( pow ( 10000022 , 20000003 ) )",
                 "(x / 2)^-0.5 ≥ i·10^-3"),
                ("div ( div ( 30111111 , 30222222 ) , div ( 10000001 , 30222222 ) ) = 30111111",
                 "x / y / (1 / y) = x"),
                ("add ( 30111111 , 30222222 , 30333333 ) = add ( add ( 30111111 , 30222222 ) , 30333333 )",
                 "x + y + a = (x + y) + a"),                    # not "x + y + a = x + y + a"
                ("add ( 10000001 , 10000002 ) = add ( 10000001 , 10000002 )", "1 + 2 = 1 + 2")):
            tree, notes, error = language.parse(self.statement(words))
            self.assertIsNone(error, words)
            self.assertEqual(language.plain(tree), expected)
        self.assertEqual(language.fmt_value(complex(6e-17, 1)), "1i")       # rounding residue is not shown
        self.assertEqual(language.fmt_value(complex(-1, 1e-17)), "-1")

    def test_identity_checker(self):
        values = language.name_values()
        good = language.parse(self.statement("mul ( 30111111 , 10000002 ) = add ( 30111111 , 30111111 )"))[0]
        bad = language.parse(self.statement("div ( add ( 30111111 , 30222222 ) , 30222222 ) = 30111111"))[0]
        root = language.parse(self.statement("pow ( mul ( 30111111 , 30111111 ) , 10000000 . 12000000 ) "
                                                "= 30111111"))[0]
        self.assertEqual(language.check_identity(good, values)["verdict"], "TRUE")
        self.assertEqual(language.check_identity(bad, values)["verdict"], "FALSE")
        self.assertEqual(language.check_identity(root, values)["verdict"], "TRUE-POSITIVE")
        apart = [t.word for t in self.statement("( 10000000 . 12000000 != 20000000 . 12000000 )")]
        self.assertEqual(language._judge_words(apart, 0, language.name_values())["verdict"], "TRUE")   # 0.5 and -0.5

    def test_false_blocks(self):
        """Every readable block of the message is true, so the false ones are made here."""
        values, x = language.name_values(), "30111111"
        square = "( pow ( %s , 10000002 ) := 10000010 ) " % x                      # x squared is 4
        for block, expected in (
                ("( %s := 10000011 ) ( %s = 10000011 )" % (x, x), "TRUE"),
                ("( %s := 10000011 ) ( %s = 10000012 )" % (x, x), "FALSE"),
                ("( %s := 10000011 ) ( %s = 10000011 ) ( %s != 10000011 )" % (x, x, x), "FALSE"),
                (square + "( %s = 10000002 ) or ( %s = 20000002 )" % (x, x), "TRUE"),
                (square + "( %s = 10000002 ) or ( %s = 20000003 )" % (x, x), "FALSE"),       # not a solution
                (square + "( %s = 10000002 )" % x, "FALSE")):                                # one is not listed
            words = [token.word for token in self.statement("( " + block + " )")]
            self.assertEqual(language._judge_words(words, 0, values)["verdict"], expected, block)

    def test_tolerant_grammar_records_what_it_accepts(self):
        tree, notes, error = language.parse(self.statement("10000001 sub 10000001 = 10000000"))
        self.assertIsNone(error)
        self.assertEqual([note for _, note in notes], ["operator written between its operands"])
        self.assertIsNotNone(language.parse(self.statement("sub ( 10000001 , 10000001 , 10000001 ) = 20000001"))[2])


class MenuTest(unittest.TestCase):
    """The rivals of the search: a reading or a role that did not work would lose for the wrong reason."""

    def test_readings_of_a_number(self):
        most, least = "most significant digit first", "least significant digit first"
        node = ("num", "20000012", "13000000")                  # base 4: 12 is six, 21 is nine, .3 is 3/4
        for reading, expected in (((4, most, "sign digit"), Fraction(-27, 4)),
                                  ((4, most, "complement"), 6 - 4 ** 7 + Fraction(3, 4)),
                                  ((4, most, "no sign"), 2 * 4 ** 7 + 6 + Fraction(3, 4)),
                                  ((4, least, "sign digit"), -(9 * 4 ** 5 + Fraction(3, 4 ** 7))),
                                  ((10, most, "sign digit"), Fraction(-123, 10))):
            self.assertEqual(blind.number(node, reading), (expected, False), reading)
        self.assertEqual(blind.number(("num", "10000012", None), (5, most, "sign digit")), (7, True))
        self.assertRaises(ArithmeticError, blind.number, ("num", "10000005", None), (4, most, "sign digit"))

    def test_roles_of_an_operator(self):
        seven, two = Fraction(7), Fraction(2)
        for role, expected in (("add", 9), ("sub", 5), ("rsub", -5), ("mul", 14), ("div", Fraction(7, 2)),
                               ("rdiv", Fraction(2, 7)), ("pow", 49), ("rpow", 128), ("max", 7), ("min", 2),
                               ("mod", 1)):
            self.assertEqual(blind.binary(role, seven, two), expected, role)
        for role, expected in (("identity", 7), ("negative", -7), ("reciprocal", Fraction(1, 7)), ("square", 49),
                               ("times i", 7j), ("times -i", -7j)):
            self.assertEqual(blind.unary(role, seven), expected, role)
        self.assertAlmostEqual(blind.unary("square root", Fraction(-4)), 2j)


@needs_message
class CheckTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.facts = check.analyse()
        cls.where = dict((language.where(group[0].start), result) for result, group in cls.facts["distinct"])

    def test_the_published_report(self):
        """results/check.txt is what the program prints, to the character."""
        self.maxDiff = 2000
        self.assertEqual(printed(check.report, self.facts) + "\n" + command_line.SIGNATURE + "\n",
                         published("check.txt"))

    def places(self, verdict):
        return [language.where(group[0].start) for result, group in self.facts["distinct"]
                if result["verdict"] == verdict]

    def test_structure(self):
        facts = self.facts
        self.assertEqual((len(facts["top"]), len(facts["distinct_items"])), (486, 163))
        self.assertEqual((len(facts["statements"]), len(facts["distinct"])), (738, 289))
        self.assertEqual(Counter(len(v) for v in facts["distinct_items"].values()),
                         {1: 2, 2: 47, 3: 86, 4: 18, 6: 10})
        self.assertEqual(sum(len(key) for key in facts["distinct_items"]), 6252)
        self.assertEqual(6252 * 16, 100032)                     # bits without the repetitions
        self.assertEqual(round(14245 / 6252.0, 2), 2.28)        # the whole against one copy of each item
        hydrogen = [key for key in facts["distinct_items"] if key[1] == "31020000" and len(key) > 100]
        self.assertEqual([len(key) for key in hydrogen], [185, 185])
        self.assertEqual((6252 - 185, (6252 - 185) * 16), (6067, 97072))
        self.assertEqual((len(facts["distinct_items"]), 486 // 162, 486 % 162), (163, 3, 0))
        balance = facts["balance"]
        self.assertEqual((balance["open"], balance["close"], balance["final_depth"]), (2753, 2745, 8))
        self.assertEqual(language.where(balance["last_balanced"]), "p50.39.1")
        self.assertEqual([(language.where(d["at"]), d["missing"], language.where(d["opened"]))
                          for d in facts["bracket_defects"]],
                         [("p50.46.2", 4, "p50.39.2"), ("p70.25.5", 4, "p70.18.5")])

    def test_vocabulary(self):
        words = set(corpus.words())
        self.assertEqual(len([w for w in words if w[:2] == "30"]), 20)          # variables
        self.assertEqual(set(w for w in words if w[:2] == "31"), set(language.NAMES))
        self.assertEqual(Counter(kind for _, _, kind in language.NAMES.values()),
                         {"constant": 20, "nuclide": 20, "property": 19, "molecule": 13, "body": 11,
                          "particle": 3, "number": 2})
        self.assertEqual(len(language.NAMES), 88)

    def test_copies(self):
        differing = self.facts["near_copies"]                   # copies of one entry that are not identical
        self.assertEqual(len(differing), 1)
        self.assertEqual(language.label(differing[0]["heading"]), "H-1")
        self.assertEqual([(a, b) for _, a, b in differing[0]["words"]], [("10000010", "10000001")])

    def test_summary_of_the_distinct_statements(self):
        count = self.facts["distinct_verdicts"]
        as_written = sum(count[v] for v in ("TRUE", "DEFINITION", "FACT", "STATED", "AGREES"))
        failing = sum(count[v] for v in ("FALSE", "DIFFERS", "ILL-TYPED", "MALFORMED", "UNREADABLE"))
        self.assertEqual((as_written, count["TRUE-POSITIVE"], count["AGREES-AFTER"], failing), (186, 2, 71, 30))
        noted = [place for place, result in self.where.items() if result.get("notes")
                 and result["verdict"] in ("TRUE", "DEFINITION", "FACT", "STATED", "AGREES")]
        self.assertEqual(len(noted), 4)
        constants = [result["verdict"] for result, _ in self.facts["distinct"][93:114]]   # statements 94 to 114
        self.assertEqual(Counter(constants), {"TRUE": 16, "FALSE": 4, "ILL-TYPED": 1})

    def test_totals(self):
        self.assertEqual(dict(self.facts["verdicts"]),
                         {"TRUE": 351, "AGREES": 75, "AGREES-AFTER": 142, "DEFINITION": 66, "FACT": 22,
                          "STATED": 4, "FALSE": 31, "TRUE-POSITIVE": 6, "DIFFERS": 25, "MALFORMED": 11,
                          "ILL-TYPED": 3, "UNREADABLE": 2})
        self.assertEqual(sum(self.facts["verdicts"].values()), 738)   # every statement has a verdict
        self.assertEqual(dict(self.facts["distinct_verdicts"]),
                         {"TRUE": 102, "AGREES": 38, "AGREES-AFTER": 71, "DEFINITION": 33, "FACT": 11,
                          "STATED": 2, "FALSE": 10, "TRUE-POSITIVE": 2, "DIFFERS": 13, "MALFORMED": 5,
                          "ILL-TYPED": 1, "UNREADABLE": 1})

    def test_false_and_unreadable_statements(self):
        self.assertEqual(self.places("FALSE"), ["p37.45.7", "p37.48.1", "p38.2.2", "p38.5.6", "p38.23.7",
                                                "p40.11.4", "p44.43.2", "p45.2.4", "p45.4.2", "p45.22.6"])
        self.assertEqual(self.places("TRUE-POSITIVE"), ["p38.33.1", "p38.40.4"])
        self.assertEqual(self.places("ILL-TYPED"), ["p45.26.3"])
        self.assertEqual(self.places("MALFORMED"), ["p39.26.4", "p47.45.4", "p47.48.5", "p48.7.4", "p48.15.1"])
        self.assertEqual(self.places("UNREADABLE"), ["p63.6.2"])
        self.assertEqual(self.places("DIFFERS"),
                         ["p45.47.3", "p47.18.6", "p49.15.5", "p57.38.5", "p58.27.5", "p59.18.2", "p59.21.3",
                          "p59.36.5", "p60.4.1", "p61.6.2", "p61.41.2", "p63.15.2", "p67.8.3"])

    def test_repairs(self):
        self.assertIn("mul for add at p37.46.3", self.where["p37.45.7"]["repairs"])
        self.assertIn("10000020 for 10000120 at p38.25.5", self.where["p38.23.7"]["repairs"])
        self.assertTrue(self.where["p39.26.4"]["repairs"])                     # the quadratic formula
        self.assertEqual([self.where[place]["repaired"]["verdict"]
                          for place in ("p47.45.4", "p47.48.5", "p48.7.4", "p48.15.1")],
                         ["DIFFERS", "AGREES", "AGREES", "AGREES"])           # H-2 (mass, binding), He-3, He-4
        self.assertAlmostEqual(self.where["p47.45.4"]["repaired"]["detail"][0][1], 0.9987, places=4)
        self.assertEqual(self.where["p60.4.1"]["digit_repairs"], ["13013012 for 12013012 at p60.5.7"])
        self.assertEqual(self.where["p63.15.2"]["digit_repairs"], ["10000022 for 10000002 at p63.17.1"])
        self.assertEqual(self.where["p58.27.5"]["digit_repairs"], ["12121320 for 10121320 at p58.28.7"])
        self.assertEqual(sorted(place for place, result in self.where.items() if result.get("digit_repairs")),
                         ["p45.47.3", "p58.27.5", "p60.4.1", "p61.41.2", "p61.6.2", "p63.15.2"])

    def test_records(self):
        sun_age, earth_mass = self.where["p46.8.6"], self.where["p59.8.6"]
        self.assertEqual(sun_age["verdict"], "AGREES")
        self.assertAlmostEqual(sun_age["values"][0] / (4.57e9 * 365.25 * 86400), 1.0, places=3)
        self.assertEqual((earth_mass["verdict"], earth_mass["change_kinds"]), ("AGREES-AFTER", ["plus"]))
        self.assertEqual(self.where["p47.28.7"]["verdict"], "AGREES")           # five hydrogen lines
        self.assertAlmostEqual(self.where["p47.28.7"]["values"][0], 0.21106, places=5)
        self.assertEqual(self.where["p59.28.5"]["change_kinds"], ["plus", "unit"])   # the year, in T_Pl
        self.assertAlmostEqual(self.where["p45.47.3"]["values"][0], 5578.1, places=1)   # the Sun: not 5778 K

    def test_defects(self):
        listed = check.errata(self.facts)
        self.assertEqual(len(listed), 74)
        self.assertEqual(Counter(row[0] for row in listed),
                         {"brackets": 2, "digits": 1, "syntax": 6, "malformed": 5, "false": 10, "restricted": 2,
                          "ill-typed": 1, "unreadable": 1, "plus": 10, "sign": 6, "unit": 9, "si": 2, "bounds": 1,
                          "names": 1, "nuclide": 1, "kepler": 2, "copies": 1, "differs": 13})
        origins = Counter(check.origin_of(kind, key)[1] for kind, _, _, key in listed)
        self.assertEqual(origins, {"encoding": 49, "text": 21, "both": 2, "design": 2})
        plus = [text for kind, _, text, _ in listed if kind == "plus"]       # 'add' written for 'mul'
        self.assertEqual(sum(int(text.split("(")[1].split()[0]) for text in plus), 198)
        self.assertEqual(sum(text.count("in 2 lines") for kind, _, text, _ in listed if kind == "unit"), 9)
        self.assertEqual([language.where(places[0]) for kind, places, _, _ in listed if kind == "sign"],
                         ["p45.44.2", "p57.42.6", "p57.45.7", "p58.20.3", "p58.23.4", "p60.29.6"])

    def test_single_values(self):
        value = lambda place: self.where[place]["values"][0]
        self.assertAlmostEqual(value("p47.18.6") / 2.176434e-8 / 1e-20, 7.6815, places=4)    # 1H, Planck masses
        self.assertAlmostEqual(value("p49.15.5") / 1.66053906660e-27, 19.25, places=2)       # 17O, in u
        self.assertAlmostEqual(value("p61.6.2"), 7108.2, places=1)                           # Moon's atmosphere, kg
        self.assertAlmostEqual(value("p57.38.5") / 5.7909e10 / 1e-80, 1.0, places=3)         # Mercury's axis
        self.assertAlmostEqual(self.where["p59.36.5"]["total"], 1.0195, places=4)
        self.assertAlmostEqual(self.where["p60.4.1"]["total"], 0.7496, places=4)
        self.assertAlmostEqual(self.where["p61.41.2"]["total"], 0.9876, places=4)
        self.assertAlmostEqual(float(self.where["p44.43.2"]["right"]), 1809.153, places=3)   # for 1836.153
        self.assertAlmostEqual(self.where["p45.4.2"]["right"] / 9.1093837015e-31, 1839.684, places=2)
        second, first = self.where["p67.8.3"]["values"][1], self.where["p47.28.7"]["values"][1]
        self.assertAlmostEqual(second / first, 1.0608 / 4.0608, places=4)                    # the red line of hydrogen
        copies = dict((language.where(group[0].start), len(group)) for _, group in self.facts["distinct"])
        self.assertEqual((copies["p36.1.1"], copies["p36.7.4"], copies["p36.16.1"]), (6, 6, 3))
        words = corpus.words()
        self.assertEqual([language.where(i) for i, w in enumerate(words) if w == "31330100"],
                         ["p57.25.5", "p70.33.5"])
        self.assertEqual([language.where(i) for i, w in enumerate(words) if w == "31130100"],
                         ["p46.12.3", "p56.39.4"])
        self.assertEqual(language.base4(1729), "123001")

    def test_compositions(self):
        """A sum of one is not enough where the fact sheet gives the gases."""
        venus = self.where["p58.38.4"]
        self.assertEqual((venus["verdict"], round(venus["total"], 4)), ("AGREES-AFTER", 1.0003))
        statement = [group[0] for result, group in self.facts["distinct"] if result is venus][0]
        swap = {"31021020": "31021011", "31021011": "31021020"}                    # CO2 and N2
        toks = [language.Token(t.index, swap.get(t.word, t.word)) for t in self.facts["tokens"]]
        wrong = check.judge_member(toks, statement, language.name_values())
        self.assertEqual((wrong["verdict"], round(wrong["total"], 4)), ("DIFFERS", 1.0003))

    def test_third_law(self):
        table = dict((language.label(row["body"]), row) for row in self.facts["kepler"])
        self.assertEqual(len(table), 9)
        self.assertEqual(sorted(name for name, row in table.items() if row["problem"]), ["Mercury*", "Venus"])
        self.assertAlmostEqual(table["Venus"]["ratio"], 0.8613, places=4)
        self.assertAlmostEqual(table["Mercury*"]["axis_for_period"] / 5.7909e10, 1.0, places=3)
        for name, row in table.items():
            if not row["problem"]:
                self.assertLess(abs(row["ratio"] - 1.0), 0.003, name)

    def test_authors_key(self):
        key, words = authors.KEY, set(corpus.words())
        self.assertEqual(len(key), 103)
        self.assertTrue(all(word in words for word in key))
        self.assertEqual(sorted(w for w in words if w[0] in "03" and w[:2] != "30" and w not in key), ["31330100"])
        for word in key:                                        # every word of the key has a reading here
            self.assertTrue(word in language.STRUCTURE or word in language.RELATIONS
                            or word in language.OPERATORS or word in language.NAMES, word)
        self.assertEqual(sorted(authors.FROM_THE_KEY), ["31003111", "31003112"])
        self.assertEqual(sorted(authors.DIFFERS_FROM_THE_KEY), ["31002013"])
        self.assertEqual([word for word in key if word not in authors.FROM_THE_KEY
                          and not authors.agrees(word, check.short_name(word))], ["31002013"])
        names = [check.short_name(word) for word in key]
        for word in key:                                        # and no other name of the language would agree
            self.assertLessEqual(sum(authors.agrees(word, name) for name in names), 1, word)
        self.assertEqual([(language.where(s.start), a["verdict"], b["verdict"])
                          for s, a, b in self.facts["planck_constant"]],
                         [("p45.10.6", "TRUE", "FALSE"), ("p45.32.5", "TRUE", "FALSE")])
        self.assertEqual(language.Token(0, "12313101").value, 11729)     # the key says 1729

    def test_every_origin_is_used(self):
        used = [check.origin_entry(kind, key) for kind, _, _, key in check.errata(self.facts)]
        self.assertNotIn(None, used)                            # every defect is compared with the text
        self.assertEqual(set(name for table, name in used if table == "ORIGIN"),
                         set(authors.ORIGIN))
        self.assertEqual(set(name for table, name in used if table == "ORIGIN_OF_KIND"),
                         set(authors.ORIGIN_OF_KIND))

    def test_differences_found_only_by_comparison(self):
        tokens = self.facts["tokens"]
        index = dict((language.where(i), i) for i in range(len(tokens)))
        places = [place for place, _, _ in authors.ONLY_BY_COMPARISON if place is not None]
        self.assertEqual(len(authors.ONLY_BY_COMPARISON), 18)
        self.assertTrue(all(place in index for place in places))

        def number(place, skip):                                # whole . fraction, some words after the place
            i = index[place] + skip
            self.assertEqual(tokens[i + 1].kind, "point")
            return tokens[i].value + tokens[i + 2].value / 4.0 ** 7

        self.assertAlmostEqual(number("p40.9.4", 3), 2.71826, places=5)      # e: the text has 2.78183
        self.assertAlmostEqual(number("p46.32.2", 0), 1.5075, places=4)      # 18_O in the Sun: the text has 1.57
        self.assertAlmostEqual(number("p60.8.2", 0), 0.00897, places=5)      # argon: the text has 0.00930
        for place, text, digits in (("p44.42.4", 137.035999, 137.03613), ("p47.32.6", 4.06063, 4.06079),
                                    ("p59.40.6", 0.139, 0.13995), ("p60.6.7", 0.20862, 0.20850),
                                    ("p62.34.4", 0.71, 0.71027), ("p45.8.5", 7.68513, 7.68549)):
            self.assertAlmostEqual(number(place, 0), digits, places=5)
            self.assertGreater(abs(number(place, 0) - text), 1.0 / 4 ** 7)     # more than the last digit
            self.assertLess(abs(number(place, 0) / text - 1), 0.01)


class SolutionsCommandTest(unittest.TestCase):
    """The command that writes the section of the README, on a copy made here."""

    def test_check_and_write(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder)
        path = os.path.join(folder, "README.md")
        with io.open(path, "w", encoding="utf-8") as handle:
            handle.write("before\n" + solutions.BEGIN + "\nold\n" + solutions.END + "\nafter\n")

        def run(*argv):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                return solutions.main(list(argv)), out.getvalue()

        with mock.patch.object(solutions, "README", path), \
                mock.patch.object(solutions, "section", lambda: "new ħ"), \
                mock.patch.object(corpus, "lines", lambda: []):
            self.assertEqual(run("--check")[0], 1)
            self.assertEqual(run(), (0, "new ħ\n"))            # printing changes nothing
            self.assertEqual(run("--check")[0], 1)
            self.assertEqual(run("--write")[0], 0)
            self.assertEqual(run("--check")[0], 0)
        with io.open(path, encoding="utf-8") as handle:
            self.assertEqual(handle.read(), "before\n" + solutions.BEGIN + "\nnew ħ\n" + solutions.END + "\nafter\n")


@needs_message
class SolutionsTest(unittest.TestCase):
    def test_section_of_the_readme(self):
        lines = solutions.section_lines()
        rows = [line for line in lines if line.startswith("| ")]
        signs = len(language.STRUCTURE) + len(language.RELATIONS) + len(language.OPERATORS)
        self.assertEqual(signs, 16)
        self.assertEqual(len(rows), 3 + signs + 88 + 289)                      # three table headers
        statements = dict((row.split(" | ")[0][2:], row) for row in rows[-289:])
        self.assertEqual(sorted(statements, key=int), [str(n) for n in range(1, 290)])
        self.assertIn("(x + y) / y = x | **false as written**", statements["54"])
        self.assertIn("**cannot be parsed**", statements["85"])
        self.assertIn("`( x := 0 ) ( y = div ( add ( mul ( -1 , a )", statements["85"])
        self.assertEqual(sum("**" in row for row in statements.values()), 30)
        self.assertEqual(sum("only after a correction" in row for row in statements.values()), 71)
        self.assertEqual(sum("positive values only" in row for row in statements.values()), 2)


@needs_message
class BlindTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.facts = blind.analyse()

    def test_the_published_report(self):
        """results/blind.txt is what the command prints, to the character."""
        self.maxDiff = 2000
        self.assertEqual(printed(command_line.main, ["blind"]), published("blind.txt"))

    def test_word_length(self):
        ranked = sorted(self.facts["lengths"], key=lambda row: row[2])
        self.assertEqual(ranked[0][:2] + ranked[0][3:], (8, 0, 14245, 394))
        self.assertEqual(ranked[1][0], 16)
        self.assertEqual(round(ranked[0][2]), 75015)
        self.assertEqual(round(ranked[1][2] - ranked[0][2]), 5150)

    def test_brackets(self):
        pairs = self.facts["pairs"]
        self.assertEqual(pairs[0], (256, language.OPEN, language.CLOSE, 8))
        self.assertEqual(pairs[1][0], 6)                        # the next best pair returns to zero six times
        self.assertEqual(len(pairs), 37)

    def test_kinds(self):
        kinds = self.facts["kinds"]
        self.assertEqual(Counter(kinds.values()), {"prefix": 6, "infix": 6, "separator": 1, "point": 1})
        self.assertEqual(set(w for w, k in kinds.items() if k == "prefix"), set(language.OPERATORS))
        self.assertEqual(kinds[language.COMMA], "separator")
        self.assertEqual(kinds[language.POINT], "point")

    def test_search_returns_the_key(self):
        statements = self.facts["statements"]
        self.assertEqual(len(statements), 62)
        self.assertEqual(sum(1 for _, tree in statements if not blind.prefix_words(tree)), 21)
        survivors = [row for row in self.facts["search"] if row[0] >= 0]
        self.assertEqual(len(blind.READINGS), 24)
        self.assertEqual(len(survivors), 8)
        true, reading, relations, operators, scores = survivors[0]
        self.assertEqual((true, reading), (61, (4, "most significant digit first", "sign digit")))
        self.assertEqual(survivors[1][0], 58)
        self.assertEqual(dict(relations), dict((w, r) for w, r in language.RELATIONS.items() if r != ":="))
        self.assertEqual(dict((w, blind.KEY_ROLE[r]) for w, r in language.OPERATORS.items()),
                         operators)
        for word, rows in scores.items():                       # every operator has one best role
            self.assertGreater(rows[0][0], rows[1][0], word)
        self.assertEqual(sorted(rows[0][:2] for rows in scores.values()),
                         [(3, 3), (4, 4), (6, 6), (7, 7), (8, 8), (12, 13)])
        false = [language.where(start) for start, tree in statements
                 if not blind.holds(tree, reading, operators, relations[tree[1]])]
        self.assertEqual(false, ["p38.23.7"])


if __name__ == "__main__":
    unittest.main()
