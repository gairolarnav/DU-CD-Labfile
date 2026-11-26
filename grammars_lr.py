"""
grammars_lr.py -- the hardcoded example grammars shared by the four LR demos.
EDIT ME: add, change or remove grammars here (or pass your own list to run_demo).
"""

EXPR = """
    E -> E + T | T
    T -> T * F | F
    F -> ( E ) | id
"""

POINTERS = """
    S -> L = R | R
    L -> * R | id
    R -> L
"""

LALR_FAIL = """
    S -> a A d | b B d | a B e | b A e
    A -> c
    B -> c
"""

PARENS = """
    S -> ( S ) | x
"""
