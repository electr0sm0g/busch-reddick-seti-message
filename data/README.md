# Data

In the repository this directory holds only this note. The programs read one file from
it, `busch_reddick_message.txt`, which every reader writes on their own computer:

```bash
python3 -m brdecode extract --download
```

makes one request to arxiv.org and keeps only the digits. From a copy of the PDF that you
downloaded yourself (on Windows, `python` instead of `python3`):

```bash
python3 -m brdecode extract PAPER.pdf
```

The PDF is that of M. W. Busch and R. M. Reddick, "Testing SETI Message Designs",
[arXiv:0911.3976](https://arxiv.org/abs/0911.3976). Versions 1 and 3 give the same digits
(version 2 is the same file as version 3).

| File | Content | Source |
|---|---|---|
| `busch_reddick_message.txt` (not in the repository) | the 14,245 groups of 8 base-4 digits, in the printed layout: 2035 lines of 7 groups, with the page marked | PDF pages 36–78 |

## Why the digits are not here

The message is the work of the two authors of the paper, who hold the rights to it. The
paper is on arXiv under arXiv's non-exclusive distribution licence, which lets arXiv
distribute it and gives readers no licence to redistribute. The file is therefore listed
in `.gitignore`, and its own header says that it must not be committed or published.

## Conventions

Lines starting with `#` are comments. Line and page breaks carry no meaning; they are kept
so that a position can be given as page, line and group of the PDF (`p46.30.5`). Ten
groups contain the digits 5 or 6. They are in the source and are not corrected.

## Reliability

Nothing is typed. `brdecode/extract.py` reads the text layer of the PDF, checks the layout
(46 lines on page 36, 48 on pages 37 to 77, 21 on page 78, seven groups to a line) and
writes the file only if the SHA-256 of the 14,245 groups, joined by single blanks, is

    c6050b9f23881b55a6fe61ce0f547ea67bac0fb19f1afe432be367c17b81dd28

That is the value of the transcription from which everything in `results/` was computed.
The same sequence was obtained with two other programs (pypdf and Apple PDFKit); see
[docs/method.md](../docs/method.md), section 1. Every item of the message is sent at
least twice, and all copies agree except in one word, which differs in the source.

---

Author and contact: Etienne Lacoche, <etienne.lacoche@pm.me>
