"""
lr0_parser.py  --  LR(0) parser (prototype 5 of 8)

WHAT IT DOES
  Builds the canonical collection of LR(0) items (a DFA whose states are sets of
  "A -> α . β" items) and turns it into ACTION/GOTO tables.  A completed item
  (A -> α .) reduces on EVERY terminal -- there is no lookahead at all.  That is what
  separates it from the LL(1) parser (bottom-up, rightmost derivation in reverse) and
  makes it the weakest LR variant: any state with a completed item plus anything else
  is a conflict.  The standard expression grammar is NOT LR(0); the demo shows this.

Needs first_follow.py, lr_common.py, grammars_lr.py in the same folder.
"""
from lr_common import build_collection, run_demo
from grammars_lr import EXPR, PARENS

EXAMPLES = [
    ("expression grammar",            EXPR,   "id + id * id", True),
    ("S -> ( S ) | x  (a true LR(0) grammar)", PARENS, "( ( x ) )",    True),
]


def build_lr0(g):
    states, trans = build_collection(g, use_la=False)           
    reduce_set = lambda i, item: g["terminals"] + ["$"]         
    return states, trans, reduce_set, ""


if __name__ == "__main__":
    run_demo("LR(0)", EXAMPLES, build_lr0)
