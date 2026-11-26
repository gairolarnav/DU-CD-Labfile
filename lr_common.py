"""
lr_common.py  --  machinery shared by LR(0), SLR(1), LALR(1) and CLR(1)

All four parsers use the SAME closure(), goto(), state-collection builder, table
builder and parse driver.  They differ in exactly two places:
  1. whether items carry a lookahead  (LR(0)/SLR: no;  LALR/CLR: yes), and
  2. which lookaheads a completed item (A -> α .) may reduce on -- the `reduce_set`
     function each parser supplies:
        LR(0):  every terminal           SLR(1): FOLLOW(A)
        LALR(1) / CLR(1): the item's own lookahead (LALR merges same-core states first)

ITEM FORMAT: a tuple (production_index, dot_position, lookahead).
  lookahead is None for LR(0)-style items.  Production 0 is the augmented rule S' -> S.

Needs first_follow.py in the same folder.
"""
from first_follow import (parse_grammar, get_nonterminals, compute_first, compute_follow,
                          first_of_string, fmt_prod, print_grid, END)


def make_grammar(text):
    """Parse text, add the augmented production S' -> S as production 0, and precompute
    FIRST/FOLLOW.  Returns a plain dict."""
    prods, start = parse_grammar(text)
    nts = get_nonterminals(prods)
    aug = start + "'"
    while aug in nts:
        aug += "'"
    prods = [(aug, (start,))] + prods
    nts = [aug] + nts
    terminals, symbols = [], []                 
    for _, rhs in prods:
        for X in rhs:
            if X not in symbols:
                symbols.append(X)
            if X not in nts and X not in terminals:
                terminals.append(X)
    first = compute_first(prods, nts)
    follow = compute_follow(prods, nts, aug, first)
    return dict(prods=prods, nts=nts, terminals=terminals, symbols=symbols,
                first=first, follow=follow)


def closure(items, g, use_la):
    """If the dot is before a nonterminal B, add B -> .γ for every B-production.
    With lookaheads (LR(1)), the new items get lookahead FIRST(β a) where the item
    being expanded is  A -> α . B β , a."""
    result = set(items)
    work = list(items)
    while work:
        p, dot, la = work.pop()
        rhs = g["prods"][p][1]
        if dot < len(rhs) and rhs[dot] in g["nts"]:
            B = rhs[dot]
            if use_la:
                lookaheads = first_of_string(rhs[dot + 1:] + (la,), g["first"], g["nts"])
            else:
                lookaheads = {None}
            for q, (lhs, _) in enumerate(g["prods"]):
                if lhs == B:
                    for b in lookaheads:
                        item = (q, 0, b)
                        if item not in result:
                            result.add(item)
                            work.append(item)
    return frozenset(result)


def goto(items, X, g, use_la):
    """Move the dot over X in every item that allows it, then take the closure."""
    moved = {(p, d + 1, la) for (p, d, la) in items
             if d < len(g["prods"][p][1]) and g["prods"][p][1][d] == X}
    return closure(moved, g, use_la) if moved else frozenset()


def build_collection(g, use_la):
    """Canonical collection: start from closure({S' -> .S}) and keep applying goto
    until no new state appears.  Returns (states, transitions) where
    transitions[(state_index, symbol)] = state_index."""
    start = closure({(0, 0, END if use_la else None)}, g, use_la)
    states, index, trans = [start], {start: 0}, {}
    i = 0
    while i < len(states):
        for X in g["symbols"]:
            J = goto(states[i], X, g, use_la)
            if not J:
                continue
            if J not in index:
                index[J] = len(states)
                states.append(J)
            trans[(i, X)] = index[J]
        i += 1
    return states, trans


def build_tables(states, trans, g, reduce_set):
    """ACTION[(state, terminal)] = SET of actions: ('s', j), ('r', p) or ('acc',).
    A set with more than one member is a conflict -- nothing is ever overwritten."""
    action = {}

    def add(i, a, act):
        action.setdefault((i, a), set()).add(act)

    for i, I in enumerate(states):
        for (p, d, la) in I:
            lhs, rhs = g["prods"][p]
            if d < len(rhs):                                  
                X = rhs[d]
                if X in g["terminals"]:
                    add(i, X, ("s", trans[(i, X)]))            
            elif p == 0:                                       
                add(i, END, ("acc",))
            else:                                              
                for a in reduce_set(i, (p, d, la)):            
                    add(i, a, ("r", p))
    goto_table = {(i, X): j for (i, X), j in trans.items() if X in g["nts"]}
    return action, goto_table


def describe(act, g):
    if act[0] == "s":
        return f"shift to state {act[1]}"
    if act[0] == "r":
        return "reduce by " + fmt_prod(*g["prods"][act[1]])
    return "accept"


def find_conflicts(action, g):
    """Return [(state, lookahead, kind, text)] for every cell with several actions."""
    terms = g["terminals"] + [END]
    out = []
    for (i, a), acts in sorted(action.items(), key=lambda kv: (kv[0][0], terms.index(kv[0][1]))):
        if len(acts) > 1:
            n_reduce = sum(1 for x in acts if x[0] == "r")
            kind = "reduce/reduce" if n_reduce > 1 else "shift/reduce"
            text = "  vs  ".join(describe(x, g) for x in sorted(acts))
            out.append((i, a, kind, text))
    return out


def format_state(I, g):
    """Item lines for one state.  Items with the same core share a line; their
    lookaheads (if any) are listed after a comma, e.g.  E -> E . + T , $ / +"""
    cores = {}
    for p, d, la in I:
        cores.setdefault((p, d), []).append(la)
    lines = []
    for (p, d) in sorted(cores):
        lhs, rhs = g["prods"][p]
        body = list(rhs)
        body.insert(d, ".")
        text = f"{lhs} -> {' '.join(body)}"
        if cores[(p, d)] != [None]:
            text += " , " + " / ".join(sorted(cores[(p, d)]))
        lines.append(text)
    return lines


def print_states(states, g):
    for i, I in enumerate(states):
        print(f"I{i}:")
        for line in format_state(I, g):
            print("    " + line)


def fmt_cell(acts):
    if not acts:
        return ""
    names = []
    for x in sorted(acts):
        names.append("acc" if x[0] == "acc" else f"{x[0]}{x[1]}")
    return "/".join(names)


def print_lr_table(action, goto_table, g, n_states):
    terms = g["terminals"] + [END]
    nts = g["nts"][1:]                                          # hide S'
    rows = []
    for i in range(n_states):
        row = [str(i)]
        row += [fmt_cell(action.get((i, a))) for a in terms]
        row += [str(goto_table[(i, A)]) if (i, A) in goto_table else "" for A in nts]
        rows.append(row)
    print("(sN = shift to state N, rN = reduce by production N, acc = accept; "
          "'/' marks a conflict)")
    print_grid(["state"] + terms + nts, rows, divider=len(terms) + 1)


def lr_parse(action, goto_table, g, tokens):
    """Standard table-driven shift/reduce loop.  The stack alternates
    state, symbol, state, symbol, ... Returns (accepted, trace_rows)."""
    stack, tokens, pos, rows, step = [0], tokens + [END], 0, [], 1
    while True:
        state, a = stack[-1], tokens[pos]
        shown, rest = " ".join(map(str, stack)), " ".join(tokens[pos:])
        cell = action.get((state, a))
        if not cell:
            rows.append([str(step), shown, rest, f"ERROR: no action for state {state} on {a}"])
            return False, rows
        act = next(iter(cell))
        if act[0] == "s":
            rows.append([str(step), shown, rest, f"shift {act[1]}"])
            stack += [a, act[1]]
            pos += 1
        elif act[0] == "r":
            lhs, rhs = g["prods"][act[1]]
            rows.append([str(step), shown, rest, "reduce " + fmt_prod(lhs, rhs)])
            del stack[len(stack) - 2 * len(rhs):]               
            stack += [lhs, goto_table[(stack[-1], lhs)]]        
        else:
            rows.append([str(step), shown, rest, "accept"])
            return True, rows
        step += 1


def run_demo(method, examples, build):
    """examples: [(title, grammar_text, sentence, verbose)].
    build(g) -> (states, transitions, reduce_set, note).  verbose=True also prints
    every item set and the full ACTION/GOTO table."""
    for title, text, sentence, verbose in examples:
        g = make_grammar(text)
        print("=" * 78)
        print(f"{method}  --  {title}")
        print("=" * 78)
        for n, (lhs, rhs) in enumerate(g["prods"]):
            print(f"  ({n}) {fmt_prod(lhs, rhs)}")

        states, trans, reduce_set, note = build(g)
        print(f"\nNumber of states: {len(states)}{note}")
        action, goto_table = build_tables(states, trans, g, reduce_set)
        conflicts = find_conflicts(action, g)

        if verbose:
            print("\nItem sets:")
            print_states(states, g)
            print("\nACTION / GOTO table:")
            print_lr_table(action, goto_table, g, len(states))

        if conflicts:
            print(f"\nCONFLICTS ({len(conflicts)}):")
            for i, a, kind, text_ in conflicts:
                print(f"  state {i}, lookahead {a!r}: {kind}   ({text_})")
            print("\nItems of the conflicting state(s):")
            for i in sorted({c[0] for c in conflicts}):
                print(f"  I{i}:")
                for line in format_state(states[i], g):
                    print("      " + line)
            print(f"\n=> This grammar is NOT {method}: a table cell holds several actions,")
            print("   so there is no deterministic parse.\n")
        else:
            print(f"\nNo conflicts: this grammar is {method}.")
            ok, trace = lr_parse(action, goto_table, g, sentence.split())
            print(f"\nParsing: {sentence}")
            print_grid(["step", "stack (state symbol state ...)", "input", "action"], trace)
            print("RESULT:", "ACCEPTED" if ok else "REJECTED")
            print()
