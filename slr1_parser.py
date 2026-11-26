"""
slr1_parser.py  --  SLR(1) parser (prototype 6 of 8)

WHAT IT DOES
  Uses exactly the same LR(0) item sets as the previous program, but a completed item
  A -> α . reduces only on terminals in FOLLOW(A) instead of on every terminal.  That
  single change removes the conflicts the expression grammar had under LR(0).  It is
  still crude: FOLLOW(A) ignores the context of the state, so grammars like the
  pointer/assignment grammar below still produce spurious conflicts.

Needs first_follow.py, lr_common.py, grammars_lr.py in the same folder.
"""
from lr_common import build_collection, run_demo, make_grammar
from first_follow import format_set
from grammars_lr import EXPR, POINTERS

EXAMPLES = [
    ("expression grammar",                  EXPR,     "id + id * id", True),
    ("S -> L = R | R ...  (not SLR(1))",    POINTERS, "* id = id",    False),
]


def build_slr1(g):
    states, trans = build_collection(g, use_la=False)           # same LR(0) item sets
    # THE difference from LR(0): reduce A -> α . only on FOLLOW(A)
    reduce_set = lambda i, item: g["follow"][g["prods"][item[0]][0]]
    note = "\n\nFOLLOW sets used for reductions:\n" + "\n".join(
        f"  FOLLOW({A}) = {format_set(g['follow'][A])}" for A in g["nts"][1:])
    return states, trans, reduce_set, note


if __name__ == "__main__":
    run_demo("SLR(1)", EXAMPLES, build_slr1)
