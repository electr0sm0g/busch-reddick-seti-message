"""The message, read from a plain-text file in ``data/``.

That file is not distributed with the repository: the digits are the work of
the paper's authors. ``python -m brdecode extract`` writes it from the PDF of
the paper. Once written it is the single source of truth; nothing in the code
duplicates its content. Lines starting with ``#`` are comments.

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
import io
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
MESSAGE = "busch_reddick_message.txt"

# Printed layout of the message (arXiv:0911.3976, PDF pages 36-78).
FIRST_PAGE = 36
LINES_ON_FIRST_PAGE = 46
LINES_PER_PAGE = 48
GROUPS_PER_LINE = 7


class MissingMessage(IOError):
    """The file of digits has not been written yet."""


def path():
    return os.path.join(DATA_DIR, MESSAGE)


def available():
    return os.path.exists(path())


def lines():
    """The message as printed: 2035 lines of seven 8-digit groups."""
    if not available():
        raise MissingMessage(
            "%s is not there.\nThe digits of the message are not distributed with this repository. "
            "Write the file from the PDF of the paper:\n"
            "    python -m brdecode extract --download     (one request to arxiv.org)\n"
            "    python -m brdecode extract PAPER.pdf      (a copy that you downloaded)" % path())
    with io.open(path(), encoding="utf-8") as handle:
        return [line.rstrip("\n") for line in handle if line.strip() and not line.startswith("#")]


def words():
    """The 14,245 groups of the message, in order."""
    return " ".join(lines()).split()


def position(index):
    """(PDF page, line on that page, group on that line), all counted from 1,
    of the group with 0-based number ``index``."""
    line, group = divmod(index, GROUPS_PER_LINE)
    if line < LINES_ON_FIRST_PAGE:
        return FIRST_PAGE, line + 1, group + 1
    page, line = divmod(line - LINES_ON_FIRST_PAGE, LINES_PER_PAGE)
    return FIRST_PAGE + 1 + page, line + 1, group + 1
