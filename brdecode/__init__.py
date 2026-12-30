"""Machine check of the Busch-Reddick SETI test message (arXiv:0911.3976, 2009).

Modules
-------
extract     writes the digits to data/ from the PDF of the paper (they are not distributed here)
corpus      the digits read from data/, and positions in the printed layout
language    the words, the grammar, the evaluator and the model checker
reference   the physical and astronomical values the message is checked against
check       every statement judged, every defect listed
blind       five tests that find the structure, the numerals and the operators without the key
authors     the authors' key and decoded text, for comparison only
solutions   the key and every reading as Markdown (embedded in the README)

Author:  Etienne Lacoche
Contact: etienne.lacoche@pm.me
"""

__version__ = "1.0.0"
__author__ = "Etienne Lacoche"
__email__ = "etienne.lacoche@pm.me"
