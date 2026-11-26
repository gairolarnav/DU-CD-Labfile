"""
lalr1_parser.py  --  LALR(1) parser (prototype 7 of 8)

WHAT IT DOES
  Items now carry a lookahead (LR(1) items [A -> α . β , a]) so a reduction happens only
  on the lookaheads that can really follow in THAT state -- more precise than SLR's
  FOLLOW sets.  To keep the table as small as SLR/LR(0) (12 states for the expression
  grammar instead of 22), states with the same core (same items ignoring lookaheads) are
  merged and their lookaheads united.  Merging can create reduce/reduce conflicts that full
  LR(1) does not have -- the third demo grammar shows one.

  (Teaching shortcut: we build the full LR(1) collection first and merge afterwards.
   Real tools like yacc/bison compute the merged lookaheads directly to avoid the blow-up.)

Needs first_follow.py, lr_common.py, grammars_lr.py in the same folder.
Run:  python3 lalr1_parser.py
"""
from lr_common import build_collection, run_demo
from grammars_lr import EXPR, POINTERS, LALR_FAIL

EXAMPLES = [
    ("expression grammar",                       EXPR,      "id + id * id", True),
    ("S -> L = R | R ...  (SLR fails, LALR ok)", POINTERS,  "* id = id",    False),
    ("S -> a A d | b B d | a B e | b A e ... (LR(1) but not LALR(1))", LALR_FAIL, "a c d", False),
]


def build_lalr1(g):
    states1, trans1 = build_collection(g, use_la=True)          

    core = lambda I: frozenset((p, d) for p, d, _ in I)      
    new_index, mapping, merged = {}, [], []
    for I in states1:
        c = core(I)
        if c not in new_index:                                 
            new_index[c] = len(merged)
            merged.append(set())
        merged[new_index[c]] |= I                             
        mapping.append(new_index[c])                            

    trans = {(mapping[i], X): mapping[j] for (i, X), j in trans1.items()}
    states = [frozenset(s) for s in merged]
    reduce_set = lambda i, item: [item[2]]                      
    return states, trans, reduce_set, f"   (merged from {len(states1)} LR(1) states)"


if __name__ == "__main__":
    run_demo("LALR(1)", EXAMPLES, build_lalr1)
