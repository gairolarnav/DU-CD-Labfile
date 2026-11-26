"""
lexer.py  --  Lexical analysis (prototype 2 of 8)

WHAT IT DOES
  A lexer turns a character stream into a token stream: it groups characters into
  lexemes (longest match wins), classifies each (keyword, identifier, number...), and
  throws away whitespace and comments.  Each token class is described by a regular
  expression -- i.e. a finite automaton -- which is the formal tool the later parsing
  stages (context-free grammars) do NOT use; the lexer handles the "regular" part of
  the language, the parser handles the nested structure.

"""
import re

SOURCE = """\
/* demo program
   for the lexer */
int main() {
    float x1 = 3.14e2;     // a comment
    if (x1 >= 10 && count != 0) {
        total += x1 * 2;
    }
    char *s = "hello";
    y = x1 @ 2;
}
"""

KEYWORDS = {"int", "float", "char", "if", "else", "while", "for", "return"}

TOKEN_SPEC = [
    ("COMMENT",  r"//[^\n]*|/\*.*?\*/"),
    ("NUMBER",   r"\d+(?:\.\d+)?(?:[eE][+-]?\d+)?"),
    ("ID",       r"[A-Za-z_]\w*"),                
    ("STRING",   r'"(?:\\.|[^"\\\n])*"'),
    ("OP",       r"==|!=|<=|>=|&&|\|\||\+\+|--|\+=|-=|\*=|/=|[+\-*/%=<>!&|]"),
    ("DELIM",    r"[(){}\[\];,]"),
    ("NEWLINE",  r"\n"),
    ("SKIP",     r"[ \t\r]+"),
    ("MISMATCH", r"."),                             
]
MASTER = re.compile("|".join(f"(?P<{name}>{pat})" for name, pat in TOKEN_SPEC), re.DOTALL)


def tokenize(code):
    """Return (tokens, errors).  A token is (type, lexeme, line, column)."""
    tokens, errors = [], []
    line, line_start = 1, 0
    for m in MASTER.finditer(code):
        kind, text = m.lastgroup, m.group()
        col = m.start() - line_start + 1

        if "\n" in text:
            line += text.count("\n")
            line_start = m.start() + text.rfind("\n") + 1

        if kind in ("SKIP", "NEWLINE", "COMMENT"):
            continue                               
        if kind == "ID" and text in KEYWORDS:
            kind = "KEYWORD"
        if kind == "MISMATCH":
            errors.append(f"line {line}, col {col}: illegal character {text!r}")
            continue                                
        tokens.append((kind, text, line, col))
    return tokens, errors


if __name__ == "__main__":
    print("SOURCE:")
    for n, src_line in enumerate(SOURCE.splitlines(), 1):
        print(f"  {n:2} | {src_line}")

    tokens, errors = tokenize(SOURCE)

    print("\nTOKENS:")
    print(f"  {'line:col':9} {'type':8} lexeme")
    print(f"  {'-' * 9} {'-' * 8} {'-' * 12}")
    for kind, text, ln, col in tokens:
        print(f"  {ln:>3}:{col:<5} {kind:8} {text}")

    print(f"\n{len(tokens)} tokens, {len(errors)} lexical error(s)")
    for e in errors:
        print("  ERROR", e)

    symbols = {}
    for kind, text, ln, col in tokens:
        if kind == "ID":
            symbols.setdefault(text, (ln, col))
    print("\nSYMBOL TABLE (identifier -> first seen at line:col):")
    for name, (ln, col) in symbols.items():
        print(f"  {name:6} -> {ln}:{col}")
