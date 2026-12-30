"""Command-line entry point.

    python -m brdecode extract PAPER.pdf | --download
    python -m brdecode check
    python -m brdecode blind
    python -m brdecode all

The digits of the message are not distributed with the repository; "extract"
writes them to data/ from the PDF of the paper (arXiv:0911.3976).

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""
import sys

from . import __author__, __email__, __version__
from . import blind, check, corpus, extract

COMMANDS = {
    "check": lambda argv: check.main(),
    "blind": lambda argv: blind.main(),
}
ORDER = ("check", "blind")
# printed as the last line of every report, so that saved output stays signed
SIGNATURE = "brdecode %s -- %s <%s>" % (__version__, __author__, __email__)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    command, rest = argv[0], argv[1:]
    if command == "extract":
        return extract.main(rest)
    if command != "all" and command not in COMMANDS:
        print("unknown command %r\n%s" % (command, __doc__))
        return 2
    try:
        if command == "all":
            for name in ORDER:
                print("\n" + "#" * 110 + "\n# python -m brdecode %s\n" % name + "#" * 110 + "\n")
                COMMANDS[name]([])
        else:
            COMMANDS[command](rest)
    except corpus.MissingMessage as error:
        print(error)
        return 1
    print("\n" + SIGNATURE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
