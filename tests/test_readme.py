"""The README must embed the key and the plain text exactly as the programs produce them.

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
import io
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from brdecode import corpus, solutions  # noqa: E402


class ReadmeTest(unittest.TestCase):
    @unittest.skipUnless(corpus.available(), "the digits are not in data/: run python -m brdecode extract")
    def test_readme_embeds_the_current_section(self):
        with io.open(solutions.README, encoding="utf-8") as handle:
            embedded = solutions.embedded(handle.read())
        self.assertIsNotNone(embedded, "the markers are missing from README.md")
        self.assertEqual(embedded, solutions.section(),
                         "README.md is stale: run python -m brdecode.solutions --write")

    def test_numbered_points_of_the_errata(self):
        errata = os.path.join(os.path.dirname(solutions.README), "docs", "errata.md")
        with io.open(errata, encoding="utf-8") as handle:
            points = re.findall(r"^\| E(\d+) \|", handle.read(), flags=re.M)
        self.assertEqual([int(n) for n in points], list(range(1, 44)))       # "43 numbered points"


if __name__ == "__main__":
    unittest.main()
