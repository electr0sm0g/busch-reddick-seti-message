"""The message, read from a plain-text file in ``data/``.

That file is not distributed with the repository: the digits are the work of
the paper's authors. ``python -m brdecode extract`` writes it from the PDF of
the paper. Once written it is the single source of truth; nothing in the code
duplicates its content. Lines starting with ``#`` are comments.

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
import hashlib
import io
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
MESSAGE = "busch_reddick_message.txt"
# SHA-256 of the 14,245 groups joined by single blanks
MESSAGE_SHA256 = "c6050b9f23881b55a6fe61ce0f547ea67bac0fb19f1afe432be367c17b81dd28"

# Printed layout of the message (arXiv:0911.3976, PDF pages 36-78).
FIRST_PAGE = 36
LINES_ON_FIRST_PAGE = 46
LINES_PER_PAGE = 48
GROUPS_PER_LINE = 7


class MissingMessage(IOError):
    """The file of digits has not been written yet, or is not the one that was written."""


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
    with io.open(path(), encoding="utf-8", errors="replace") as handle:
        out = [line.rstrip("\n") for line in handle if line.strip() and not line.startswith("#")]
    if digest(" ".join(out).split()) != MESSAGE_SHA256:
        raise MissingMessage(
            "%s has been changed: its digits are not those of the paper.\n"
            "Delete it and write it again with python -m brdecode extract." % path())
    return out


def digest(groups):
    """SHA-256 of a list of groups, as compared with MESSAGE_SHA256."""
    return hashlib.sha256(" ".join(groups).encode("utf-8")).hexdigest()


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
