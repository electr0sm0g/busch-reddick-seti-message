"""The digits of the message, taken from the PDF of the paper.

The message is the work of the authors of the paper and is not distributed
with this repository. This module rebuilds ``data/busch_reddick_message.txt``
from the PDF, which arXiv gives to every reader:

    https://arxiv.org/abs/0911.3976        (versions 1 and 3 give the same digits)

Run:  python -m brdecode extract PAPER.pdf     from a copy that you downloaded
      python -m brdecode extract --download    one request to arxiv.org; only the digits are kept

How the PDF is read
-------------------
The file is a PDF 1.3 written by Quartz from a Word document: a classic
cross-reference table, no object streams, content streams compressed with
Flate. On pages 36 to 78 every piece of text is one string, shown by ``Tj`` at
a position set by ``cm``; a printed line is one to three such pieces, and a
piece can end in the middle of a group. The module

1. reads the cross-reference table and walks the page tree;
2. inflates the content streams of pages 36 to 78;
3. collects the pieces of text with their positions, joins the pieces of one
   line from left to right and splits the line at the blanks;
4. keeps the lines made of groups of eight digits (the only other line is the
   title on page 36) and checks the layout: 46 lines on page 36, 48 on pages
   37 to 77, 21 on page 78, seven groups to a line;
5. compares the SHA-256 of the 14,245 groups with the value recorded below,
   which is that of the transcription the results of this repository were
   computed from. Nothing is written if it differs.

This is not a general PDF reader. It stops with an error on anything it was
not written for.

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
import hashlib
import io
import os
import re
import sys
import zlib
from http.client import HTTPException

from . import __author__, __email__, __version__
from . import corpus

ARXIV_ABSTRACT = "https://arxiv.org/abs/0911.3976"
ARXIV_PDF = "https://arxiv.org/pdf/0911.3976v3"
KNOWN_PDF = {
    "46319369c0d086524c59ec23db9ea73b60c2c6447652c90ffc497b53be251ce1": "version 1",
    "0c462605022ee8d9246a42c74046b4760f08d69bdd16189ac85aee57f5f73a5f": "version 2 or 3",
}
FIRST_PAGE, LAST_PAGE = corpus.FIRST_PAGE, 78
GROUPS = 14245
# SHA-256 of the 14,245 groups joined by single blanks
MESSAGE_SHA256 = "c6050b9f23881b55a6fe61ce0f547ea67bac0fb19f1afe432be367c17b81dd28"
LINE_TOLERANCE = 2.0           # pieces whose heights differ by less are on one line (lines are 13 points apart)
GROUP = re.compile(r"^[0-9]{8}$")           # 0-9, not 0-3: the source has ten groups with a 5 or a 6


class PdfError(Exception):
    pass


# ----------------------------------------------------------------------------
# PDF objects
# ----------------------------------------------------------------------------
class Name(str):
    """A PDF name, without its slash."""


class Ref(object):
    __slots__ = ("number",)

    def __init__(self, number):
        self.number = number


class Operator(str):
    """A bare word of a content stream."""


WHITE = b" \t\r\n\f\x00"
DELIMITERS = b"()<>[]{}/%"
NUMBER = re.compile(br"[+-]?(?:\d+\.?\d*|\.\d+)")
REFERENCE = re.compile(br"(\d+)\s+(\d+)\s+R(?![A-Za-z0-9])")
ESCAPES = {b"n": b"\n", b"r": b"\r", b"t": b"\t", b"b": b"\b", b"f": b"\f", b"(": b"(", b")": b")", b"\\": b"\\"}


def skip_blanks(data, pos):
    while pos < len(data):
        if data[pos:pos + 1] in WHITE:
            pos += 1
        elif data[pos:pos + 1] == b"%":                      # a comment runs to the end of its line
            while pos < len(data) and data[pos:pos + 1] not in b"\r\n":
                pos += 1
        else:
            break
    return pos


def read_string(data, pos):
    """A literal string, ``pos`` on its opening bracket. Returns (bytes, position after it)."""
    depth, pos, out = 1, pos + 1, []
    while depth:
        if pos >= len(data):
            raise PdfError("a string does not end")
        char = data[pos:pos + 1]
        pos += 1
        if char == b"\\":
            char = data[pos:pos + 1]
            pos += 1
            if char in ESCAPES:
                out.append(ESCAPES[char])
            elif char.isdigit():                             # up to three octal digits
                digits = char
                while len(digits) < 3 and data[pos:pos + 1].isdigit():
                    digits += data[pos:pos + 1]
                    pos += 1
                out.append(bytes(bytearray([int(digits, 8) & 255])))
            elif char in (b"\r", b"\n"):                     # a line break that is not part of the string
                if char == b"\r" and data[pos:pos + 1] == b"\n":
                    pos += 1
            else:
                out.append(char)
            continue
        if char == b"(":
            depth += 1
        elif char == b")":
            depth -= 1
            if not depth:
                break
        out.append(char)
    return b"".join(out), pos


def read_value(data, pos, operators=False):
    """One object at ``pos``. Returns (value, position after it). With ``operators``,
    a bare word is an Operator and a reference is not looked for (content streams)."""
    pos = skip_blanks(data, pos)
    two, one = data[pos:pos + 2], data[pos:pos + 1]
    if two == b"<<":
        table, pos = {}, pos + 2
        while True:
            pos = skip_blanks(data, pos)
            if data[pos:pos + 2] == b">>":
                return table, pos + 2
            key, pos = read_value(data, pos, operators)
            if not isinstance(key, Name):
                raise PdfError("a dictionary key is not a name")
            table[key], pos = read_value(data, pos, operators)
    if one == b"[":
        items, pos = [], pos + 1
        while True:
            pos = skip_blanks(data, pos)
            if data[pos:pos + 1] == b"]":
                return items, pos + 1
            if pos >= len(data):
                raise PdfError("an array does not end")
            item, pos = read_value(data, pos, operators)
            items.append(item)
    if one == b"(":
        return read_string(data, pos)
    if one == b"<":
        end = data.index(b">", pos)
        digits = re.sub(br"\s+", b"", data[pos + 1:end])
        return bytes(bytearray.fromhex((digits + b"0" * (len(digits) % 2)).decode("ascii"))), end + 1
    if one == b"/":
        end = pos + 1
        while end < len(data) and data[end:end + 1] not in WHITE + DELIMITERS:
            end += 1
        return Name(data[pos + 1:end].decode("latin-1")), end
    if not operators:
        match = REFERENCE.match(data, pos)
        if match:
            return Ref(int(match.group(1))), match.end()
    match = NUMBER.match(data, pos)
    if match:
        text = match.group(0)
        return (float(text) if b"." in text else int(text)), match.end()
    end = pos
    while end < len(data) and data[end:end + 1] not in WHITE + DELIMITERS:
        end += 1
    if end == pos:
        raise PdfError("unexpected byte %r at offset %d" % (one, pos))
    word = data[pos:end].decode("latin-1")
    if operators:
        return Operator(word), end
    return {"true": True, "false": False, "null": None}.get(word, Operator(word)), end


class Pdf(object):
    """The objects of a PDF file with a classic cross-reference table."""

    def __init__(self, data):
        if not data.startswith(b"%PDF-"):
            raise PdfError("not a PDF file")
        self.data, self.offsets, self.trailer = data, {}, None
        marks = [m.start() for m in re.finditer(br"startxref", data)]
        if not marks:
            raise PdfError("no cross-reference table")
        position, seen = int(NUMBER.search(data, marks[-1] + 9).group(0)), set()
        while position is not None and position not in seen:        # the newest table first, then /Prev
            seen.add(position)
            position = self._table(position)

    def _table(self, pos):
        data = self.data
        pos = skip_blanks(data, pos)
        if data[pos:pos + 4] != b"xref":
            raise PdfError("the cross-reference table is a stream: not the kind of file this was written for")
        pos += 4
        while True:
            pos = skip_blanks(data, pos)
            if data[pos:pos + 7] == b"trailer":
                break
            head = re.compile(br"(\d+)\s+(\d+)").match(data, pos)
            if not head:
                raise PdfError("damaged cross-reference table")
            first, count, pos = int(head.group(1)), int(head.group(2)), head.end()
            for number in range(first, first + count):
                entry = re.compile(br"\s*(\d{10}) (\d{5}) ([nf])").match(data, pos)
                if not entry:
                    raise PdfError("damaged cross-reference table")
                pos = entry.end()
                if entry.group(3) == b"n" and number not in self.offsets:
                    self.offsets[number] = int(entry.group(1))
        trailer, _ = read_value(data, pos + 7)
        if self.trailer is None:
            self.trailer = trailer
        return trailer.get("Prev")

    def get(self, value):
        """The value itself, or the object a reference points to."""
        return self.object(value.number)[0] if isinstance(value, Ref) else value

    def object(self, number):
        """(value, stream bytes or None) of an indirect object; the stream is decoded."""
        data = self.data
        if number not in self.offsets:
            raise PdfError("object %d is not in the cross-reference table" % number)
        head = re.compile(br"\s*(\d+)\s+(\d+)\s+obj").match(data, self.offsets[number])
        if not head or int(head.group(1)) != number:
            raise PdfError("object %d is not where the cross-reference table says" % number)
        value, pos = read_value(data, head.end())
        pos = skip_blanks(data, pos)
        if data[pos:pos + 6] != b"stream":
            return value, None
        pos += 6
        pos += 2 if data[pos:pos + 2] == b"\r\n" else 1
        raw = data[pos:pos + self.get(value["Length"])]
        filters = self.get(value.get("Filter", []))
        for name in (filters if isinstance(filters, list) else [filters]):
            if name != "FlateDecode":
                raise PdfError("stream filter %s is not handled" % name)
            raw = zlib.decompress(raw)
        return value, raw

    def pages(self):
        """The page dictionaries, in order."""
        found = []

        def walk(node, depth):
            if depth > 32:
                raise PdfError("the page tree is too deep")
            node = self.get(node)
            if node.get("Type") == "Pages":
                for kid in self.get(node["Kids"]):
                    walk(kid, depth + 1)
            else:
                found.append(node)

        walk(self.get(self.trailer["Root"])["Pages"], 0)
        return found

    def content(self, page):
        """The content stream of a page, decoded."""
        contents = page["Contents"]
        if isinstance(contents, Ref):
            value, stream = self.object(contents.number)
            if stream is not None:
                return stream
            contents = value                                 # a reference to an array of streams
        return b"\n".join(self.object(part.number)[1] for part in contents)


# ----------------------------------------------------------------------------
# Text of a page
# ----------------------------------------------------------------------------
IDENTITY = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
UNHANDLED = ("Td", "TD", "T*", "'", '"', "BI")      # they do not occur on the pages of the message


def multiply(m, n):
    """The matrix of "first m, then n"."""
    return (m[0] * n[0] + m[1] * n[2], m[0] * n[1] + m[1] * n[3],
            m[2] * n[0] + m[3] * n[2], m[2] * n[1] + m[3] * n[3],
            m[4] * n[0] + m[5] * n[2] + n[4], m[4] * n[1] + m[5] * n[3] + n[5])


def pieces(content):
    """[(x, y, text)] for every string shown on a page, at the origin of its text matrix."""
    found, stack, ctm, text_matrix, operands, pos = [], [], IDENTITY, IDENTITY, [], 0
    while True:
        pos = skip_blanks(content, pos)
        if pos >= len(content):
            return found
        value, pos = read_value(content, pos, operators=True)
        if not isinstance(value, Operator):
            operands.append(value)
            continue
        if value == "q":
            stack.append(ctm)
        elif value == "Q":
            if not stack:
                raise PdfError("Q without q")
            ctm = stack.pop()
        elif value == "cm":
            ctm = multiply(tuple(float(x) for x in operands[-6:]), ctm)
        elif value == "BT":
            text_matrix = IDENTITY
        elif value == "Tm":
            text_matrix = tuple(float(x) for x in operands[-6:])
        elif value in ("Tj", "TJ"):
            shown = operands[-1] if value == "Tj" else b"".join(x for x in operands[-1] if isinstance(x, bytes))
            placed = multiply(text_matrix, ctm)
            found.append((placed[4], placed[5], shown.decode("latin-1")))
        elif value in UNHANDLED:
            raise PdfError("operator %s is not handled" % value)
        operands = []


def lines_of(content):
    """The printed lines of a page, from the top: each a list of blank-separated words."""
    rows = []
    for x, y, text in sorted(pieces(content), key=lambda piece: -piece[1]):
        if rows and abs(rows[-1][0] - y) < LINE_TOLERANCE:
            rows[-1][1].append((x, text))
        else:
            rows.append([y, [(x, text)]])
    lines = ["".join(text for _, text in sorted(row, key=lambda piece: piece[0])).split() for _, row in rows]
    return [line for line in lines if line]


def digit_lines(content):
    """The lines of a page that are groups of eight digits."""
    return [line for line in lines_of(content) if all(GROUP.match(word) for word in line)]


def expected_lines(page):
    return (corpus.LINES_ON_FIRST_PAGE if page == FIRST_PAGE else 21 if page == LAST_PAGE
            else corpus.LINES_PER_PAGE)


def message(data):
    """{page: [line, ...]} for PDF pages 36 to 78, each line seven groups; checked against the known layout."""
    pdf = Pdf(data)
    pages = pdf.pages()
    if len(pages) != LAST_PAGE:
        raise PdfError("%d pages, not %d: not the paper" % (len(pages), LAST_PAGE))
    by_page = {}
    for page in range(FIRST_PAGE, LAST_PAGE + 1):
        lines = lines_of(pdf.content(pages[page - 1]))
        other = [line for line in lines if not all(GROUP.match(word) for word in line)]
        if len(other) != (1 if page == FIRST_PAGE else 0):           # the title of the supplement
            raise PdfError("page %d: unexpected text %r" % (page, " ".join(other[-1])))
        lines = [line for line in lines if line not in other]
        if len(lines) != expected_lines(page) or any(len(line) != corpus.GROUPS_PER_LINE for line in lines):
            raise PdfError("page %d: %d lines of digits, not %d lines of %d groups"
                           % (page, len(lines), expected_lines(page), corpus.GROUPS_PER_LINE))
        by_page[page] = lines
    return by_page


def digest(by_page):
    words = [word for page in sorted(by_page) for line in by_page[page] for word in line]
    return len(words), hashlib.sha256(" ".join(words).encode("ascii")).hexdigest()


# ----------------------------------------------------------------------------
# The file in data/
# ----------------------------------------------------------------------------
HEADER = """\
# The test message of M. W. Busch and R. M. Reddick, "Testing SETI Message
# Designs", arXiv:0911.3976 (2009), Supplementary Material 3 ("Test Message,
# Encoded"), PDF pages 36 to 78.
#
# THIS FILE IS NOT PART OF THE REPOSITORY. It was written on this computer by
#     python -m brdecode extract
# from a PDF of the paper with SHA-256
#     %(pdf)s
# The message is the work of its two authors, who hold the rights to it; the
# paper is on arXiv under arXiv's non-exclusive distribution licence, which
# gives readers no licence to redistribute. Do not commit or publish this file.
#
# Layout as printed: groups of 8 digits, 7 groups per line; 46 lines on page 36
# (below the section title), 48 lines on each of pages 37 to 77 and 21 lines on
# page 78. That is 2035 lines, 14,245 groups and 113,960 digits. A comment line
# "# page N" precedes the lines of each page. Line and page breaks carry no
# meaning; the message is the sequence of groups. Nothing was corrected: the
# ten groups that contain the digits 5 or 6 (pages 46 and 57) are in the source.
# SHA-256 of the groups joined by single blanks:
#     %(message)s
#
# Written by brdecode %(version)s -- %(author)s <%(email)s>
"""


def file_text(by_page, pdf_sha256):
    text = HEADER % {"pdf": pdf_sha256, "message": digest(by_page)[1], "version": __version__,
                     "author": __author__, "email": __email__}
    for page in sorted(by_page):
        text += "# page %d\n" % page + "".join(" ".join(line) + "\n" for line in by_page[page])
    return text


def fetch(url=ARXIV_PDF):
    """The bytes at ``url``: one request, no retry."""
    from urllib.request import Request, urlopen
    request = Request(url, headers={"User-Agent": "brdecode/%s (one PDF, for the person running it)" % __version__})
    with urlopen(request, timeout=60) as response:
        return response.read()


def write(data, path=None, say=print):
    """Extract the message from the bytes of the PDF and write the file in data/. Returns its path."""
    path = path or corpus.path()
    pdf_sha256 = hashlib.sha256(data).hexdigest()
    say("PDF: %d bytes, SHA-256 %s (%s)" % (len(data), pdf_sha256,
                                           KNOWN_PDF.get(pdf_sha256, "not a file this was tested with")))
    try:
        by_page = message(data)
    except (AttributeError, IndexError, OverflowError, RecursionError, TypeError) as error:
        raise PdfError("the file is damaged, or built in a way this reader does not know (%s: %s)"
                       % (type(error).__name__, error))
    count, found = digest(by_page)
    say("message: pages %d to %d, %d lines, %d groups, SHA-256 %s"
        % (FIRST_PAGE, LAST_PAGE, sum(len(lines) for lines in by_page.values()), count, found))
    if (count, found) != (GROUPS, MESSAGE_SHA256):
        raise PdfError("these are not the digits the results of this repository were computed from "
                       "(expected %d groups, SHA-256 %s); nothing was written" % (GROUPS, MESSAGE_SHA256))
    with io.open(path, "w", encoding="utf-8") as handle:
        handle.write(file_text(by_page, pdf_sha256))
    say("identical to the transcription used for the results; written to %s" % path)
    return path


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1 or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0 if argv and argv[0] in ("-h", "--help") else 2
    try:
        if argv[0] == "--download":
            print("one request to %s" % ARXIV_PDF)
            data = fetch()
        else:
            with io.open(argv[0], "rb") as handle:
                data = handle.read()
        write(data)
    except (PdfError, HTTPException, OSError, ValueError, KeyError, zlib.error) as error:
        print("extract: %s: %s" % (type(error).__name__, error))
        print("Get the PDF by hand from %s and run: python -m brdecode extract PAPER.pdf" % ARXIV_ABSTRACT)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
