"""
first_follow.py  --  FIRST and FOLLOW sets (prototype 1 of 8)

WHAT IT DOES
  FIRST(X)  = terminals that can begin a string derived from X (plus ε if X can vanish).
  FOLLOW(A) = terminals that can appear immediately after A in some sentential form
              ($ is the end-of-input marker).
  Both are computed by "keep applying the rules until nothing changes" (a fixed point).
  Every table-driven parser below (LL(1), SLR(1), LALR(1), CLR(1)) is built on these sets.

This file also holds small helpers (grammar parsing, table printing) that the other
programs import, so keep it in the same folder as them.

Run:  python3 first_follow.py
"""

EPS = "ε"  
END = "$"   

GRAMMARS = [
    ("Expression grammar (left-recursive)", """
        E -> E + T | T
        T -> T * F | F
        F -> ( E ) | id
    """),
    ("Same language, left recursion removed (has ε-productions)", """
        E  -> T E'
        E' -> + T E' | ε
        T  -> F T'
        T' -> * F T' | ε
        F  -> ( E ) | id
    """),
]


def parse_grammar(text):
    """Return (productions, start). productions = [(lhs, (sym, sym, ...)), ...].
    An ε-production has an empty tuple as its right-hand side."""
    prods, start = [], None
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        lhs, rhs = line.split("->")
        lhs = lhs.strip()
        start = start or lhs
        for alt in rhs.split("|"):
            symbols = tuple(s for s in alt.split() if s not in (EPS, "eps"))
            prods.append((lhs, symbols))
    return prods, start


def get_nonterminals(prods):
    """Left-hand sides in order of first appearance."""
    nts = []
    for lhs, _ in prods:
        if lhs not in nts:
            nts.append(lhs)
    return nts


def get_terminals(prods, nts):
    """Everything on a right-hand side that is not a nonterminal, in order of appearance."""
    ts = []
    for _, rhs in prods:
        for X in rhs:
            if X not in nts and X not in ts:
                ts.append(X)
    return ts


def fmt_prod(lhs, rhs):
    return f"{lhs} -> {' '.join(rhs) if rhs else EPS}"


def print_grid(headers, rows, divider=None):
    """Print a left-aligned text table. `divider` = column index to precede with ||."""
    widths = [max([len(h)] + [len(r[i]) for r in rows]) for i, h in enumerate(headers)]

    def line(cells):
        out = ""
        for i, c in enumerate(cells):
            if i:
                out += " || " if i == divider else " | "
            out += c.ljust(widths[i])
        return out.rstrip()

    header = line(headers)
    print(header)
    print("-" * len(header))
    for r in rows:
        print(line(r))


def first_of_string(symbols, first, nts):
    """FIRST of a sequence X1 X2 ... Xn.  Contains ε only if every Xi can vanish."""
    result = set()
    for X in symbols:
        if X not in nts:             
            result.add(X)
            return result
        result |= first[X] - {EPS}   
        if EPS not in first[X]:       
            return result
    result.add(EPS)                  
    return result


def compute_first(prods, nts):
    first = {A: set() for A in nts}
    changed = True
    while changed:                    
        changed = False
        for lhs, rhs in prods:
            new = first_of_string(rhs, first, nts)
            if not new <= first[lhs]:
                first[lhs] |= new
                changed = True
    return first


def compute_follow(prods, nts, start, first):
    follow = {A: set() for A in nts}
    follow[start].add(END)           
    changed = True
    while changed:
        changed = False
        for lhs, rhs in prods:
            for i, X in enumerate(rhs):
                if X not in nts:
                    continue
                f = first_of_string(rhs[i + 1:], first, nts)
                new = f - {EPS}
                if EPS in f:
                    new |= follow[lhs]
                if not new <= follow[X]:
                    follow[X] |= new
                    changed = True
    return follow


def format_set(s):
    return "{ " + ", ".join(sorted(s)) + " }"


def print_sets(label, sets, order):
    width = max(len(f"{label}({A})") for A in order)
    for A in order:
        print(f"  {(label + '(' + A + ')').ljust(width)} = {format_set(sets[A])}")


if __name__ == "__main__":
    for title, text in GRAMMARS:
        prods, start = parse_grammar(text)
        nts = get_nonterminals(prods)
        first = compute_first(prods, nts)
        follow = compute_follow(prods, nts, start, first)

        print("=" * 70)
        print(title)
        print("=" * 70)
        for lhs, rhs in prods:
            print("  " + fmt_prod(lhs, rhs))
        print("\nFIRST sets:")
        print_sets("FIRST", first, nts)
        print("\nFOLLOW sets:")
        print_sets("FOLLOW", follow, nts)
        print()
