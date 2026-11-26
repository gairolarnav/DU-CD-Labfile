"""
operator_precedence.py  --  Operator precedence parser (prototype 4 of 8)

WHAT IT DOES
  A bottom-up (shift-reduce) parser for "operator grammars" (no ε-productions, no two
  adjacent nonterminals).  It never builds item sets: it only compares the *terminal*
  on top of the stack with the next input terminal using a table of relations
  < (shift), = (shift, same handle) and > (reduce).  The table comes from LEADING and
  TRAILING sets, which are to this parser what FIRST/FOLLOW are to LL(1).  Distinguishing
  trait vs. the LL(1) parser: it is bottom-up and ignores nonterminals while choosing
  actions -- which is also why it silently skips unit rules like E -> T.

Needs first_follow.py in the same folder.   Run:  python3 operator_precedence.py
"""
from first_follow import (parse_grammar, get_nonterminals, get_terminals, fmt_prod,
                          print_grid, END)

GRAMMARS = [
    ("Layered expression grammar (precedence is encoded in the grammar)", """
        E -> E + T | T
        T -> T * F | F
        F -> ( E ) | id
    """, ["id + id * id", "id id"]),
    ("Ambiguous expression grammar (precedence is NOT in the grammar)", """
        E -> E + E | E * E | ( E ) | id
    """, []),
]


def check_operator_grammar(prods, nts):
    for lhs, rhs in prods:
        if not rhs:
            raise ValueError(f"not an operator grammar (ε-production): {fmt_prod(lhs, rhs)}")
        for x, y in zip(rhs, rhs[1:]):
            if x in nts and y in nts:
                raise ValueError(f"not an operator grammar (adjacent nonterminals): {fmt_prod(lhs, rhs)}")


def leading_sets(prods, nts, reverse=False):
    """LEADING(A) = terminals that can be the first terminal in a string derived from A
    (a nonterminal may sit in front of it).  Rules:  A -> a...  |  A -> B a...  =>  a in
    LEADING(A);   A -> B...  =>  LEADING(B) is inside LEADING(A).
    TRAILING is the mirror image, so we get it by reversing every right-hand side."""
    sets = {A: set() for A in nts}
    changed = True
    while changed:
        changed = False
        for lhs, rhs in prods:
            r = rhs[::-1] if reverse else rhs
            new = set()
            if r[0] not in nts:
                new.add(r[0])
            else:
                new |= sets[r[0]]
                if len(r) > 1:               
                    new.add(r[1])
            if not new <= sets[lhs]:
                sets[lhs] |= new
                changed = True
    return sets


def build_relations(prods, nts, start):
    """relation[(a, b)] = set of '<', '=', '>' .  More than one symbol = conflict."""
    leading = leading_sets(prods, nts)
    trailing = leading_sets(prods, nts, reverse=True)
    rel = {}

    def put(a, b, r):
        rel.setdefault((a, b), set()).add(r)

    for lhs, rhs in prods:
        n = len(rhs)
        for i, X in enumerate(rhs):
            if X in nts:
                continue
            if i + 1 < n and rhs[i + 1] not in nts:                      
                put(X, rhs[i + 1], "=")
            if i + 2 < n and rhs[i + 1] in nts and rhs[i + 2] not in nts:  
                put(X, rhs[i + 2], "=")
            if i + 1 < n and rhs[i + 1] in nts:                          
                for b in leading[rhs[i + 1]]:
                    put(X, b, "<")
            if i > 0 and rhs[i - 1] in nts:                              
                for b in trailing[rhs[i - 1]]:
                    put(b, X, ">")
    for b in leading[start]:                                              
        put(END, b, "<")
    for b in trailing[start]:                                             
        put(b, END, ">")
    return rel, leading, trailing


def find_handle(stack, table, nts):
    """Pop and return the handle: from the top, back to just after the terminal that is
    related '<' to the terminal above it (plus a nonterminal directly under that point)."""
    handle = []
    while True:
        X = stack.pop()
        handle.insert(0, X)
        if X in nts:
            continue
        below = next(s for s in reversed(stack) if s not in nts)  
        if table.get((below, X)) == "<":
            if stack[-1] in nts:                  
                handle.insert(0, stack.pop())
            return handle
        if below == END:
            raise SyntaxError("no handle found")


def op_parse(prods, nts, table, tokens):
    """Return (accepted, trace_rows)."""

    by_pattern = {}
    for lhs, rhs in prods:
        pattern = tuple("N" if s in nts else s for s in rhs)
        by_pattern.setdefault(pattern, (lhs, rhs))

    stack, tokens, pos, rows = [END], tokens + [END], 0, []
    while True:
        a = next(s for s in reversed(stack) if s not in nts)   
        b = tokens[pos]
        shown, rest = " ".join(stack), " ".join(tokens[pos:])
        if a == END and b == END:
            ok = len(stack) == 2
            rows.append([shown, rest, "accept" if ok else "ERROR: leftover symbols"])
            return ok, rows
        r = table.get((a, b))
        if r is None:
            rows.append([shown, rest, f"ERROR: no relation between {a} and {b}"])
            return False, rows
        if r in "<=":
            rows.append([shown, rest, f"{a} {r} {b}: shift {b}"])
            stack.append(b)
            pos += 1
        else:
            try:
                handle = find_handle(stack, table, nts)
            except SyntaxError:
                rows.append([shown, rest, f"ERROR: {a} > {b} but no handle found"])
                return False, rows
            pattern = tuple("N" if s in nts else s for s in handle)
            if pattern not in by_pattern:
                rows.append([shown, rest, f"ERROR: handle {' '.join(handle)} matches no production"])
                return False, rows
            lhs, rhs = by_pattern[pattern]
            rows.append([shown, rest, f"{a} > {b}: reduce {fmt_prod(lhs, rhs)}"])
            stack.append(lhs)


if __name__ == "__main__":
    for title, text, sentences in GRAMMARS:
        prods, start = parse_grammar(text)
        nts = get_nonterminals(prods)
        terms = get_terminals(prods, nts) + [END]

        print("=" * 78)
        print(title)
        print("=" * 78)
        for lhs, rhs in prods:
            print("  " + fmt_prod(lhs, rhs))
        check_operator_grammar(prods, nts)

        rel, leading, trailing = build_relations(prods, nts, start)
        print("\nLEADING / TRAILING:")
        for A in nts:
            print(f"  LEADING({A}) = {{ {', '.join(sorted(leading[A]))} }}"
                  f"    TRAILING({A}) = {{ {', '.join(sorted(trailing[A]))} }}")

        print("\nPrecedence table (row = terminal on stack, column = next input):")
        print_grid(["", *terms],
                   [[a] + ["/".join(sorted(rel.get((a, b), ""))) for b in terms] for a in terms])

        conflicts = {k: v for k, v in rel.items() if len(v) > 1}
        if conflicts:
            print(f"\nCONFLICTS: {len(conflicts)} pair(s) have more than one relation")
            for (a, b), v in sorted(conflicts.items()):
                print(f"  {a} vs {b}: {{ {', '.join(sorted(v))} }}")
            print("=> The grammar alone does not fix precedence/associativity here. You would")
            print("   have to override these cells by hand (e.g. '*' > '+', '+' > '+' for left-assoc).\n")
            continue

        print("\nNo conflicts: relations are unique.")
        table = {pair: next(iter(v)) for pair, v in rel.items()}   # {'<'} -> '<'
        for sentence in sentences:
            ok, trace = op_parse(prods, nts, table, sentence.split())
            print(f"\nParsing: {sentence}")
            print_grid(["stack", "input", "action"], trace)
            print("RESULT:", "ACCEPTED" if ok else "REJECTED")
        print()
