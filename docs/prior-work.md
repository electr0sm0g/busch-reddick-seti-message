# Prior work: what was already published

The question "has this been published before?" was checked by web search and reading on
30 December 2026. This page records what was found, so that the claims in the README can
be judged and corrected.

**What the authors published.** The paper
([arXiv:0911.3976](https://arxiv.org/abs/0911.3976), three versions, November and December
2009) contains the message as digits, the key, and the whole message decoded into ordinary
notation. It reports one blind decoding by hand, by the second author, in about twelve
hours, from a copy damaged on purpose (the first 10–20% and about 2% of the rest were
missing), and one-hour attempts by five students. A two-page version is the abstract [5070
of the Astrobiology Science Conference
2010](https://www.lpi.usra.edu/meetings/abscicon2010/pdf/5070.pdf). The arXiv record says
the paper appeared in *Communication with Extraterrestrial Intelligence*, ed. D. A. Vakoch
(2011).

**What else was read.**

- Wikipedia, [Active SETI](https://en.wikipedia.org/wiki/Active_SETI) and
  [Lone Signal](https://en.wikipedia.org/wiki/Lone_Signal): both report the twelve-hour
  decoding from the paper. The hailing message of the Lone Signal project (2013) was based
  on Busch's design. Neither page mentions a check of the message or an error in it.
- M. Matessa, "Algorithms for Decoding Interstellar Messages", *JBIS* 75 (2022),
  pp. 357–361, and its program ([repository](https://github.com/mmatessa/decoding-interstellar),
  one Lisp file of about 400 lines). The algorithms assign meanings to the symbols of a
  short sample message. We read the abstract and part of the program, not the article;
  the repository does not contain the Busch–Reddick digits.
- H. Zenil and others, [arXiv:2303.16045](https://arxiv.org/abs/2303.16045): a general
  decoding method, applied to the Arecibo message and to images. It does not mention the
  Busch–Reddick message in the part we read (about three quarters of the text).
- B. Keim, "Building a Better Alien-Calling Code", *Wired*, 23 November 2009, on the
  paper; and M. W. Busch, ["How To Be Understood By
  Aliens"](https://setileague.org/editor/howtobe.htm), an editorial for the SETI League,
  which shows five statements of another of his test messages, in base 8. Neither mentions
  an error in the message or a check by program. We read the *Wired* article in a copy,
  without its comments.
- R. Heller, SETI-EC ([ascl:1803.009](https://ascl.net/1803.009)): a program that writes a
  different test message, made of images.

**Not read.** The printed chapter of 2011; C. R. Chapman, "Extending the syntax used by
the Lone Signal Active SETI project" (a web page that survives only in an archive); the
"extended version" of the paper that the Lone Signal site hosted; Matessa's article and
his "How to decode interstellar messages" (*Acta Astronautica*), which were behind a
robot check. Print literature and forums were not searched.

| Finding | Earliest publication found |
|---|---|
| The key and the decoded text of the whole message | Busch and Reddick 2009 |
| A blind decoding | Busch and Reddick 2009: by hand, by the second author |
| A check of every statement by program | none |
| Any list of errors in the message, the key or the decoded text | none |
| The published digits and the published decoded text differ; which defects belong to which | none |
| The word length, brackets, numerals, relations and operators follow from the digits by mechanical tests | none; the paper describes the order in which a human reader found them |
| The key's *h* is used as ħ; one of its examples of numbers is wrong, another has no figure; one word is not listed | none |
| Mercury and Venus contradict the third law of Kepler, even after the systematic slips are corrected | none; the paper says the planets follow it |

As everywhere on this page, "none" means that the search described above found nothing.
The authors may well know of these slips; we found no erratum, and versions 2 and 3 of the
arXiv paper are the same file.

If you know of an earlier source for any line marked "none", please open an issue.

## Related messages

Messages of the same kind are listed, with links to their raw data, in the companion
repository on the "extraterrestrial" practice messages of the *NSA Technical Journal*:
[nsa-extraterrestrial-messages,
docs/prior-work.md](https://github.com/electr0sm0g/nsa-extraterrestrial-messages/blob/main/docs/prior-work.md#related-messages).

---

Author and contact: Etienne Lacoche, <etienne.lacoche@pm.me>
