"""
ll1_parser.py  --  Predictive LL(1) parser (prototype 3 of 8)

WHAT IT DOES
  Builds a table M[A, a] from FIRST and FOLLOW and drives a top-down parse with an
  explicit stack: the stack holds what we still expect to see; the table says which
  production to expand a nonterminal with, given one token of lookahead.  Unlike the
  FIRST/FOLLOW program it actually uses the sets, and unlike every LR parser below it
  works top-down (leftmost derivation) and cannot handle left recursion at all.

Needs first_follow.py in the same folder.   Run:  python3 ll1_parser.py
"""
from first_follow import (parse_grammar, get_nonterminals, get_terminals, compute_first,
                          compute_follow, first_of_string, fmt_prod, print_sets,
                          print_grid, EPS, END)

GRAMMARS = [
    ("Original expression grammar (left-recursive)", """
        E -> E + T | T
        T -> T * F | F
        F -> ( E ) | id
    """, []),
    ("Left recursion eliminated", """
        E  -> T E'
        E' -> + T E' | ε
        T  -> F T'
        T' -> * F T' | ε
        F  -> ( E ) | id
    """, ["id + id * id", "id + * id"]),
]


def build_ll1_table(prods, nts, first, follow):
    """table[(A, a)] = set of production indices.  More than one index = conflict."""
    table = {}
    for idx, (A, rhs) in enumerate(prods):
        f = first_of_string(rhs, first, nts)
        for a in f - {EPS}:                      
            table.setdefault((A, a), set()).add(idx)
        if EPS in f:                            
            for b in follow[A]:            
                table.setdefault((A, b), set()).add(idx)
    return table


def ll1_parse(prods, nts, table, start, tokens):
    """Return (accepted, trace_rows)."""
    stack = [END, start]                      
    tokens = tokens + [END]
    pos, rows = 0, []
    while True:
        top, a = stack[-1], tokens[pos]
        shown_stack, shown_input = " ".join(stack), " ".join(tokens[pos:])
        if top == END and a == END:
            rows.append([shown_stack, shown_input, "accept"])
            return True, rows
        if top not in nts:                      
            if top == a:
                rows.append([shown_stack, shown_input, f"match {a}"])
                stack.pop()
                pos += 1
                continue
            rows.append([shown_stack, shown_input, f"ERROR: expected {top}, found {a}"])
            return False, rows
        cell = table.get((top, a))              
        if not cell:
            rows.append([shown_stack, shown_input, f"ERROR: no entry M[{top}, {a}]"])
            return False, rows
        lhs, rhs = prods[next(iter(cell))]
        rows.append([shown_stack, shown_input, "expand " + fmt_prod(lhs, rhs)])
        stack.pop()
        stack.extend(reversed(rhs))             


if __name__ == "__main__":
    for title, text, sentences in GRAMMARS:
        prods, start = parse_grammar(text)
        nts = get_nonterminals(prods)
        terms = get_terminals(prods, nts) + [END]
        first = compute_first(prods, nts)
        follow = compute_follow(prods, nts, start, first)

        print("=" * 78)
        print(title)
        print("=" * 78)
        for n, (lhs, rhs) in enumerate(prods):
            print(f"  ({n}) {fmt_prod(lhs, rhs)}")
        print("\nFIRST / FOLLOW:")
        print_sets("FIRST", first, nts)
        print_sets("FOLLOW", follow, nts)

        table = build_ll1_table(prods, nts, first, follow)
        print("\nLL(1) parsing table M[nonterminal, lookahead]:")
        rows = []
        for A in nts:
            row = [A]
            for a in terms:
                cell = table.get((A, a), set())
                row.append(" ; ".join(fmt_prod(*prods[i]) for i in sorted(cell)))
            rows.append(row)
        print_grid(["M"] + terms, rows)

        conflicts = {k: v for k, v in table.items() if len(v) > 1}
        if conflicts:
            print(f"\nCONFLICTS: {len(conflicts)} table cell(s) hold more than one production")
            for (A, a), cell in sorted(conflicts.items()):
                print(f"  M[{A}, {a}]: " + "  vs  ".join(fmt_prod(*prods[i]) for i in sorted(cell)))
            print("=> NOT LL(1): the parser could not decide which production to use.")
            print("   (Left-recursive grammars are never LL(1); remove the recursion first.)\n")
            continue

        print("\nNo conflicts: the grammar is LL(1).")
        for sentence in sentences:
            ok, trace = ll1_parse(prods, nts, table, start, sentence.split())
            print(f"\nParsing: {sentence}")
            print_grid(["stack (top at right)", "input", "action"], trace)
            print("RESULT:", "ACCEPTED" if ok else "REJECTED")
        print()
