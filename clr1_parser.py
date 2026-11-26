"""
clr1_parser.py  --  CLR(1) / canonical LR(1) parser (prototype 8 of 8)

WHAT IT DOES
  Identical to LALR(1) except that states are NOT merged: two states with the same core but
  different lookahead sets stay separate.  That keeps every lookahead exact, so CLR(1)
  accepts every LR(1) grammar (including the one LALR(1) chokes on), at the price of many
  more states (22 vs 12 for the expression grammar).

Needs first_follow.py, lr_common.py, grammars_lr.py in the same folder.
"""
from lr_common import build_collection, run_demo
from grammars_lr import EXPR, POINTERS, LALR_FAIL

EXAMPLES = [
    ("expression grammar",                       EXPR,      "id + id * id", True),
    ("S -> L = R | R ...  (SLR fails, CLR ok)",  POINTERS,  "* id = id",    False),
    ("S -> a A d | b B d | a B e | b A e ... (LALR fails, CLR ok)", LALR_FAIL, "a c d", False),
]


def build_clr1(g):
    states, trans = build_collection(g, use_la=True)           
    reduce_set = lambda i, item: [item[2]]                      
    return states, trans, reduce_set, ""


if __name__ == "__main__":
    run_demo("CLR(1)", EXAMPLES, build_clr1)
