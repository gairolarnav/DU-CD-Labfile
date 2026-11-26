# Compiler Design Lab: Parsing Algorithm Prototypes

**Name:** Arnav Gairola | **Roll No.:** 2472020

Eight Python programs that demonstrate core compiler front-end algorithms on hardcoded example grammars. Each prints its tables, item sets and a parse trace.

**Requirements:** Python 3 (tested on 3.12), standard library only.

## Files

| File | Topic |
|---|---|
| `first_follow.py` | FIRST and FOLLOW sets (also shared helpers) |
| `lexer.py` | Lexical analyzer (regex-based) |
| `ll1_parser.py` | LL(1) table and predictive parser |
| `operator_precedence.py` | Operator precedence parser |
| `lr0_parser.py` | LR(0) items, ACTION/GOTO tables |
| `slr1_parser.py` | SLR(1): reduce on FOLLOW |
| `lalr1_parser.py` | LALR(1): merge same-core LR(1) states |
| `clr1_parser.py` | Canonical LR(1): no merging |
| `lr_common.py`, `grammars_lr.py` | Shared LR code and example grammars |
| `sample_output.md` | Captured output of all programs |

## Run

Keep all files in one folder, then:

```
python3 first_follow.py      # likewise for each program above
```

## Edit the grammar or input

- Parsers: change `GRAMMARS` / `EXAMPLES` at the top of the file (LR parsers: `grammars_lr.py`). Format: `A -> x y | z`, `ε` for empty, symbols separated by spaces.
- Lexer: change `SOURCE` and `TOKEN_SPEC`.

## Key results

| Grammar | Outcome |
|---|---|
| Expression grammar (`E -> E+T \| T` ...) | Not LL(1), not LR(0); accepted by SLR(1), LALR(1), CLR(1), operator precedence |
| Same, left recursion removed | LL(1) |
| `S -> L = R \| R`, `L -> * R \| id`, `R -> L` | Not SLR(1); LALR(1) and CLR(1) accept |
| `S -> a A d \| b B d \| a B e \| b A e`, `A -> c`, `B -> c` | Not LALR(1); CLR(1) accepts |

Expression grammar state counts: LR(0) = SLR = LALR = 12, CLR = 22.

## Notes

- Conflicts (shift/reduce, reduce/reduce) are listed and the program does not parse; table entries are never overwritten.
- LALR(1) is built by merging after constructing full LR(1), which is clearer but not how real tools do it.
- The operator precedence parser skips unit productions such as `E -> T`.