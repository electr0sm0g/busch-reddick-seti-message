"""The README must embed the key and the plain text exactly as the programs produce them,
and the figures in its text must be those of the programs.

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
import io
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from brdecode import authors, blind, check, corpus, language, solutions  # noqa: E402

TESTS = os.path.dirname(os.path.abspath(__file__))


class ReadmeTest(unittest.TestCase):
    @unittest.skipUnless(corpus.available(), "the digits are not in data/: run python -m brdecode extract")
    def test_readme_embeds_the_current_section(self):
        with io.open(solutions.README, encoding="utf-8") as handle:
            embedded = solutions.embedded(handle.read())
        self.assertIsNotNone(embedded, "the markers are missing from README.md")
        self.assertEqual(embedded, solutions.section(),
                         "README.md is stale: run python -m brdecode.solutions --write")

    @unittest.skipUnless(corpus.available(), "the digits are not in data/: run python -m brdecode extract")
    def test_figures_in_the_text(self):
        """Each sentence of the README that quotes a result, rebuilt from the results."""
        facts, search = check.analyse(), blind.analyse()
        where = dict((language.where(group[0].start), result) for result, group in facts["distinct"])
        count, distinct = facts["distinct_verdicts"], len(facts["distinct"])
        accepted = sum(count[v] for v in ("TRUE", "DEFINITION", "FACT", "STATED", "AGREES"))
        positive, corrected = count["TRUE-POSITIVE"], count["AGREES-AFTER"]
        failing = distinct - accepted - positive - corrected
        listed = check.errata(facts)
        origin = dict((name, 0) for name in ("encoding", "text", "both", "design"))
        for kind, _, _, key in listed:
            origin[check.origin_of(kind, key)[1]] += 1
        kinds = [kind for _, _, kind in language.NAMES.values()]
        agreed = sum(authors.agrees(word, check.short_name(word)) for word in authors.KEY
                     if word not in authors.FROM_THE_KEY)
        true = [row[0] for row in search["search"]]
        venus = [row["ratio"] for row in facts["kepler"] if language.label(row["body"]) == "Venus"][0]
        words = len(facts["tokens"])
        best_relations = max(search["search"], key=lambda row: row[0])[2]
        for sentence in (
                "prints the message as {:,} base-4 digits".format(8 * words),
                "| {:,} words of eight base-4 digits; {} statements, of which {} are distinct |".format(
                    words, len(facts["statements"]), distinct),
                "| Accepted as written | {} of the {} |".format(accepted, distinct),
                "| True for positive numbers, false for negative ones | {} |".format(positive),
                "only after a named correction | {} |".format(corrected),
                "or different from the reference | {} |".format(failing),
                "| a listing of {} entries, summed up in 35 numbered points; 9 more points are about".format(len(listed)),
                "({} words by program, the others by hand) | agrees with the authors' key on {} of its {} words |".format(
                    2 + sum(1 for kind in search["kinds"].values() if kind in ("prefix", "separator", "point"))
                    + len(best_relations), agreed, len(authors.KEY)),
                "The message is a stream of {:,} words of eight digits".format(words),
                "{} nuclides, {} molecules".format(kinds.count("nuclide"), kinds.count("molecule")),
                "Of the {} distinct statements, {} are accepted as written".format(distinct, accepted),
                "For the other {} the program".format(corrected + failing),
                "**{} agree with the reference only after a correction.**".format(corrected),
                "**{} are false, unparsable, ill-typed, unreadable or different".format(failing),
                "mass ratio of {:.0f} for 1836".format(float(where["p44.43.2"]["right"])),
                "a solar temperature of {:.0f} K where the paper says 5778 K".format(where["p45.47.3"]["values"][0]),
                "the period of Venus is {:.4f} of what".format(venus),
                "listing of defects has {} entries".format(len(listed)),
                "{encoding} of them are absent from it, so they were presumably made in the encoding, and {text} are in "
                "the text too. In {both} cases the text has one defect and the digits add another, and {design} are "
                "forms".format(**origin),
                "{} of the {} statements without names or variables are true under that reading, and the next best "
                "reading gives {}.".format(sorted(true)[-1], len(search["statements"]), sorted(true)[-2]),
                "agrees with the authors' key on {} of its {} words. Two words".format(agreed, len(authors.KEY))):
            self.assertTrue(sentence in self.text(), "not in the README: " + sentence)

    def test_number_of_tests(self):
        def cases(suite):
            for item in suite:
                if isinstance(item, unittest.TestSuite):
                    for case in cases(item):
                        yield case
                else:
                    yield item

        found = list(cases(unittest.TestLoader().discover(TESTS)))
        self.assertTrue("runs the %d tests," % len(found) in self.text(), "the README must say %d tests" % len(found))
        skipped = re.search(r"Without the digits, (\d+) of the (\d+) tests are skipped", self.text())
        self.assertEqual(int(skipped.group(2)), len(found))
        if not corpus.available():
            marked = [case for case in found if getattr(case, "__unittest_skip__", False)
                      or getattr(getattr(case, case._testMethodName), "__unittest_skip__", False)]
            self.assertEqual(int(skipped.group(1)), len(marked))

    @staticmethod
    def text():
        """The part of the README written by hand, on one line."""
        with io.open(solutions.README, encoding="utf-8") as handle:
            readme = handle.read()
        return " ".join(readme.replace(solutions.embedded(readme), "").split())

    def test_numbered_points_of_the_errata(self):
        errata = os.path.join(os.path.dirname(solutions.README), "docs", "errata.md")
        with io.open(errata, encoding="utf-8") as handle:
            points = re.findall(r"^\| E(\d+) \|", handle.read(), flags=re.M)
        self.assertEqual([int(n) for n in points], list(range(1, 45)))       # "44 numbered points", 35 + 9


if __name__ == "__main__":
    unittest.main()
