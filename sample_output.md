# Compiler Design: Lexical Analysis & Parsing Output Report

This document presents the execution outputs for various compiler construction modules, including **FIRST/FOLLOW computation**, **Lexical Analysis**, **Top-Down Parsing (LL(1))**, **Operator Precedence Parsing**, and **Bottom-Up Shift-Reduce Parsing (LR(0), SLR(1), LALR(1), CLR(1))**.

---

## Table of Contents
1. [FIRST and FOLLOW Sets (`first_follow.py`)](#1-first-and-follow-sets-first_followpy)
2. [Lexical Analyzer (`lexer.py`)](#2-lexical-analyzer-lexerpy)
3. [LL(1) Predictive Parser (`ll1_parser.py`)](#3-ll1-predictive-parser-ll1_parserpy)
4. [Operator Precedence Parser (`operator_precedence.py`)](#4-operator-precedence-parser-operator_precedencepy)
5. [LR(0) Parser (`lr0_parser.py`)](#5-lr0-parser-lr0_parserpy)
6. [SLR(1) Parser (`slr1_parser.py`)](#6-slr1-parser-slr1_parserpy)
7. [LALR(1) Parser (`lalr1_parser.py`)](#7-lalr1-parser-lalr1_parserpy)
8. [CLR(1) Canonical LR Parser (`clr1_parser.py`)](#8-clr1-canonical-lr-parser-clr1_parserpy)

---

## 1. FIRST and FOLLOW Sets (`first_follow.py`)

**Command:**
```bash
python3 first_follow.py
```

### 1.1 Expression Grammar (Left-Recursive)

**Productions:**
$$
\begin{aligned}
E &\to E + T \mid T \\
T &\to T * F \mid F \\
F &\to ( E ) \mid \text{id}
\end{aligned}
$$

| Non-Terminal | $\text{FIRST}$ Set | $\text{FOLLOW}$ Set |
| :--- | :--- | :--- |
| **$E$** | $\{ \texttt{(}, \texttt{id} \}$ | $\{ \$, \texttt{)}, \texttt{+} \}$ |
| **$T$** | $\{ \texttt{(}, \texttt{id} \}$ | $\{ \$, \texttt{)}, \texttt{*}, \texttt{+} \}$ |
| **$F$** | $\{ \texttt{(}, \texttt{id} \}$ | $\{ \$, \texttt{)}, \texttt{*}, \texttt{+} \}$ |

### 1.2 Left Recursion Removed (With $\varepsilon$-Productions)

**Productions:**
$$
\begin{aligned}
E &\to T E' \\
E' &\to + T E' \mid \varepsilon \\
T &\to F T' \\
T' &\to * F T' \mid \varepsilon \\
F &\to ( E ) \mid \text{id}
\end{aligned}
$$

| Non-Terminal | $\text{FIRST}$ Set | $\text{FOLLOW}$ Set |
| :--- | :--- | :--- |
| **$E$** | $\{ \texttt{(}, \texttt{id} \}$ | $\{ \$, \texttt{)} \}$ |
| **$E'$** | $\{ \texttt{+}, \varepsilon \}$ | $\{ \$, \texttt{)} \}$ |
| **$T$** | $\{ \texttt{(}, \texttt{id} \}$ | $\{ \$, \texttt{)}, \texttt{+} \}$ |
| **$T'$** | $\{ \texttt{*}, \varepsilon \}$ | $\{ \$, \texttt{)}, \texttt{+} \}$ |
| **$F$** | $\{ \texttt{(}, \texttt{id} \}$ | $\{ \$, \texttt{)}, \texttt{*}, \texttt{+} \}$ |

---

## 2. Lexical Analyzer (`lexer.py`)

**Command:**
```bash
python3 lexer.py
```

### 2.1 Source Code Input
```c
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
```

### 2.2 Token Stream

| Line:Col | Token Type | Lexeme | Line:Col | Token Type | Lexeme |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `3:1` | `KEYWORD` | `int` | `5:33` | `DELIM` | `{` |
| `3:5` | `ID` | `main` | `6:9` | `ID` | `total` |
| `3:9` | `DELIM` | `(` | `6:15` | `OP` | `+=` |
| `3:10` | `DELIM` | `)` | `6:18` | `ID` | `x1` |
| `3:12` | `DELIM` | `{` | `6:21` | `OP` | `*` |
| `4:5` | `KEYWORD` | `float` | `6:23` | `NUMBER` | `2` |
| `4:11` | `ID` | `x1` | `6:24` | `DELIM` | `;` |
| `4:14` | `OP` | `=` | `7:5` | `DELIM` | `}` |
| `4:16` | `NUMBER` | `3.14e2` | `8:5` | `KEYWORD` | `char` |
| `4:22` | `DELIM` | `;` | `8:10` | `OP` | `*` |
| `5:5` | `KEYWORD` | `if` | `8:11` | `ID` | `s` |
| `5:8` | `DELIM` | `(` | `8:13` | `OP` | `=` |
| `5:9` | `ID` | `x1` | `8:15` | `STRING` | `"hello"` |
| `5:12` | `OP` | `>=` | `8:22` | `DELIM` | `;` |
| `5:15` | `NUMBER` | `10` | `9:5` | `ID` | `y` |
| `5:18` | `OP` | `&&` | `9:7` | `OP` | `=` |
| `5:21` | `ID` | `count` | `9:9` | `ID` | `x1` |
| `5:27` | `OP` | `!=` | `9:14` | `NUMBER` | `2` |
| `5:30` | `NUMBER` | `0` | `9:15` | `DELIM` | `;` |
| `5:31` | `DELIM` | `)` | `10:1` | `DELIM` | `}` |

### 2.3 Diagnostics & Symbol Table

* **Summary:** `40 tokens`, `1 lexical error(s)`
* **Error Log:**
  > **ERROR** at `line 9, col 12`: illegal character `'@'`

**Symbol Table** *(Identifier $\to$ First Seen at `line:col`)*:

| Identifier | First Seen | Identifier | First Seen |
| :--- | :--- | :--- | :--- |
| `main` | `3:5` | `total` | `6:9` |
| `x1` | `4:11` | `s` | `8:11` |
| `count` | `5:21` | `y` | `9:5` |

---

## 3. LL(1) Predictive Parser (`ll1_parser.py`)

**Command:**
```bash
python3 ll1_parser.py
```

### 3.1 Original Expression Grammar (Left-Recursive)

**Numbered Productions:**
* `(0)` $E \to E + T$
* `(1)` $E \to T$
* `(2)` $T \to T * F$
* `(3)` $T \to F$
* `(4)` $F \to ( E )$
* `(5)` $F \to \text{id}$

**LL(1) Parsing Table $M[\text{Non-Terminal}, \text{Lookahead}]$:**

| $M$ | `+` | `*` | `(` | `)` | `id` | `$` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **$E$** | | | $E \to E + T$ ; $E \to T$ | | $E \to E + T$ ; $E \to T$ | |
| **$T$** | | | $T \to T * F$ ; $T \to F$ | | $T \to T * F$ ; $T \to F$ | |
| **$F$** | | | $F \to ( E )$ | | $F \to \text{id}$ | |

> **CONFLICTS (4 cells):**
> * $M[E, \texttt{(}]$: $E \to E + T$ vs $E \to T$
> * $M[E, \texttt{id}]$: $E \to E + T$ vs $E \to T$
> * $M[T, \texttt{(}]$: $T \to T * F$ vs $T \to F$
> * $M[T, \texttt{id}]$: $T \to T * F$ vs $T \to F$
> 
> **Conclusion:** **NOT LL(1)** — Left-recursive grammars are never LL(1) and require recursion elimination first.

---

### 3.2 Left Recursion Eliminated Grammar

**Numbered Productions:**
* `(0)` $E \to T E'$
* `(1)` $E' \to + T E'$
* `(2)` $E' \to \varepsilon$
* `(3)` $T \to F T'$
* `(4)` $T' \to * F T'$
* `(5)` $T' \to \varepsilon$
* `(6)` $F \to ( E )$
* `(7)` $F \to \text{id}$

**LL(1) Parsing Table $M[\text{Non-Terminal}, \text{Lookahead}]$:**

| $M$ | `+` | `*` | `(` | `)` | `id` | `$` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **$E$** | | | $E \to T E'$ | | $E \to T E'$ | |
| **$E'$** | $E' \to + T E'$ | | | $E' \to \varepsilon$ | | $E' \to \varepsilon$ |
| **$T$** | | | $T \to F T'$ | | $T \to F T'$ | |
| **$T'$** | $T' \to \varepsilon$ | $T' \to * F T'$ | | $T' \to \varepsilon$ | | $T' \to \varepsilon$ |
| **$F$** | | | $F \to ( E )$ | | $F \to \text{id}$ | |

> **Result:** **No conflicts** — The transformed grammar is **LL(1)**.

#### Parse Trace 1: `id + id * id`
| Stack *(top at right)* | Input | Action |
| :--- | :--- | :--- |
| `$ E` | `id + id * id $` | expand $E \to T E'$ |
| `$ E' T` | `id + id * id $` | expand $T \to F T'$ |
| `$ E' T' F` | `id + id * id $` | expand $F \to \text{id}$ |
| `$ E' T' id` | `id + id * id $` | match `id` |
| `$ E' T'` | `+ id * id $` | expand $T' \to \varepsilon$ |
| `$ E'` | `+ id * id $` | expand $E' \to + T E'$ |
| `$ E' T +` | `+ id * id $` | match `+` |
| `$ E' T` | `id * id $` | expand $T \to F T'$ |
| `$ E' T' F` | `id * id $` | expand $F \to \text{id}$ |
| `$ E' T' id` | `id * id $` | match `id` |
| `$ E' T'` | `* id $` | expand $T' \to * F T'$ |
| `$ E' T' F *` | `* id $` | match `*` |
| `$ E' T' F` | `id $` | expand $F \to \text{id}$ |
| `$ E' T' id` | `id $` | match `id` |
| `$ E' T'` | `$` | expand $T' \to \varepsilon$ |
| `$ E'` | `$` | expand $E' \to \varepsilon$ |
| `$` | `$` | **accept** |

**Status:** `ACCEPTED`

#### Parse Trace 2: `id + * id`
| Stack *(top at right)* | Input | Action |
| :--- | :--- | :--- |
| `$ E` | `id + * id $` | expand $E \to T E'$ |
| `$ E' T` | `id + * id $` | expand $T \to F T'$ |
| `$ E' T' F` | `id + * id $` | expand $F \to \text{id}$ |
| `$ E' T' id` | `id + * id $` | match `id` |
| `$ E' T'` | `+ * id $` | expand $T' \to \varepsilon$ |
| `$ E'` | `+ * id $` | expand $E' \to + T E'$ |
| `$ E' T +` | `+ * id $` | match `+` |
| `$ E' T` | `* id $` | **ERROR:** no entry $M[T, \texttt{*}]$ |

**Status:** `REJECTED`

---

## 4. Operator Precedence Parser (`operator_precedence.py`)

**Command:**
```bash
python3 operator_precedence.py
```

### 4.1 Layered Expression Grammar (Precedence Encoded)

**LEADING and TRAILING Sets:**
* $\text{LEADING}(E) = \{ \texttt{(}, \texttt{*}, \texttt{+}, \texttt{id} \}$ $\quad|\quad$ $\text{TRAILING}(E) = \{ \texttt{)}, \texttt{*}, \texttt{+}, \texttt{id} \}$
* $\text{LEADING}(T) = \{ \texttt{(}, \texttt{*}, \texttt{id} \}$ $\quad|\quad$ $\text{TRAILING}(T) = \{ \texttt{)}, \texttt{*}, \texttt{id} \}$
* $\text{LEADING}(F) = \{ \texttt{(}, \texttt{id} \}$ $\quad|\quad$ $\text{TRAILING}(F) = \{ \texttt{)}, \texttt{id} \}$

**Operator Precedence Table** *(Row = Stack Terminal, Column = Next Input)*:

| | `+` | `*` | `(` | `)` | `id` | `$` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`+`** | $\gtrdot$ | $\lessdot$ | $\lessdot$ | $\gtrdot$ | $\lessdot$ | $\gtrdot$ |
| **`*`** | $\gtrdot$ | $\gtrdot$ | $\lessdot$ | $\gtrdot$ | $\lessdot$ | $\gtrdot$ |
| **`(`** | $\lessdot$ | $\lessdot$ | $\lessdot$ | $\doteq$ | $\lessdot$ | |
| **`)`** | $\gtrdot$ | $\gtrdot$ | | $\gtrdot$ | | $\gtrdot$ |
| **`id`** | $\gtrdot$ | $\gtrdot$ | | $\gtrdot$ | | $\gtrdot$ |
| **`$`** | $\lessdot$ | $\lessdot$ | $\lessdot$ | | $\lessdot$ | |

> **Result:** **No conflicts** — All precedence relations are unique.

#### Parse Trace 1: `id + id * id`
| Stack | Input | Action |
| :--- | :--- | :--- |
| `$` | `id + id * id $` | $\$ \lessdot \text{id}$: shift `id` |
| `$ id` | `+ id * id $` | $\text{id} \gtrdot +$: reduce $F \to \text{id}$ |
| `$ F` | `+ id * id $` | $\$ \lessdot +$: shift `+` |
| `$ F +` | `id * id $` | $+ \lessdot \text{id}$: shift `id` |
| `$ F + id` | `* id $` | $\text{id} \gtrdot *$: reduce $F \to \text{id}$ |
| `$ F + F` | `* id $` | $+ \lessdot *$: shift `*` |
| `$ F + F *` | `id $` | $* \lessdot \text{id}$: shift `id` |
| `$ F + F * id` | `$` | $\text{id} \gtrdot \$$: reduce $F \to \text{id}$ |
| `$ F + F * F` | `$` | $* \gtrdot \$$: reduce $T \to T * F$ |
| `$ F + T` | `$` | $+ \gtrdot \$$: reduce $E \to E + T$ |
| `$ E` | `$` | **accept** |

**Status:** `ACCEPTED`

#### Parse Trace 2: `id id`
| Stack | Input | Action |
| :--- | :--- | :--- |
| `$` | `id id $` | $\$ \lessdot \text{id}$: shift `id` |
| `$ id` | `id $` | **ERROR:** no relation between `id` and `id` |

**Status:** `REJECTED`

---

### 4.2 Ambiguous Expression Grammar (Precedence Not Encoded)

**Productions:** $E \to E + E \mid E * E \mid ( E ) \mid \text{id}$  
**Sets:** $\text{LEADING}(E) = \{ \texttt{(}, \texttt{*}, \texttt{+}, \texttt{id} \}$, $\text{TRAILING}(E) = \{ \texttt{)}, \texttt{*}, \texttt{+}, \texttt{id} \}$

**Operator Precedence Table:**

| | `+` | `*` | `(` | `)` | `id` | `$` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`+`** | $\lessdot / \gtrdot$ | $\lessdot / \gtrdot$ | $\lessdot$ | $\gtrdot$ | $\lessdot$ | $\gtrdot$ |
| **`*`** | $\lessdot / \gtrdot$ | $\lessdot / \gtrdot$ | $\lessdot$ | $\gtrdot$ | $\lessdot$ | $\gtrdot$ |
| **`(`** | $\lessdot$ | $\lessdot$ | $\lessdot$ | $\doteq$ | $\lessdot$ | |
| **`)`** | $\gtrdot$ | $\gtrdot$ | | $\gtrdot$ | | $\gtrdot$ |
| **`id`** | $\gtrdot$ | $\gtrdot$ | | $\gtrdot$ | | $\gtrdot$ |
| **`$`** | $\lessdot$ | $\lessdot$ | $\lessdot$ | | $\lessdot$ | |

> **CONFLICTS (4 pairs):** `* vs *`, `* vs +`, `+ vs *`, and `+ vs +` all contain both `{ <, > }`.  
> **Conclusion:** The grammar alone does not resolve operator precedence or associativity; manual disambiguation rules (e.g., `* > +` and `+ > +` for left-associativity) are required.

---

## 5. LR(0) Parser (`lr0_parser.py`)

**Command:**
```bash
python3 lr0_parser.py
```

### 5.1 Expression Grammar (`12 States`)

**Augmented Productions:**
`(0)` $E' \to E$, `(1)` $E \to E + T$, `(2)` $E \to T$, `(3)` $T \to T * F$, `(4)` $T \to F$, `(5)` $F \to ( E )$, `(6)` $F \to \text{id}$

**Canonical Collection of LR(0) Item Sets:**
```text
I0:  E' -> . E        I4:  E -> . E + T     I7:  T -> T * . F     I10: T -> T * F .
     E -> . E + T          E -> . T              F -> . ( E )
     E -> . T              T -> . T * F          F -> . id          I11: F -> ( E ) .
     T -> . T * F          T -> . F
     T -> . F              F -> . ( E )     I8:  E -> E . + T
     F -> . ( E )          F -> ( . E )          F -> ( E . )
     F -> . id             F -> . id
                                            I9:  E -> E + T .
I1:  E' -> E .        I5:  F -> id .             T -> T . * F
     E -> E . + T
                      I6:  E -> E + . T
I2:  E -> T .              T -> . T * F
     T -> T . * F          T -> . F
                           F -> . ( E )
I3:  T -> F .              F -> . id
```

**LR(0) ACTION / GOTO Table** *(`sN` = shift to state $N$, `rN` = reduce by rule $N$, `acc` = accept)*:

| State | `+` | `*` | `(` | `)` | `id` | `$` | $E$ | $T$ | $F$ |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **0** | | | `s4` | | `s5` | | `1` | `2` | `3` |
| **1** | `s6` | | | | | `acc` | | | |
| **2** | `r2` | **`r2/s7`** | `r2` | `r2` | `r2` | `r2` | | | |
| **3** | `r4` | `r4` | `r4` | `r4` | `r4` | `r4` | | | |
| **4** | | | `s4` | | `s5` | | `8` | `2` | `3` |
| **5** | `r6` | `r6` | `r6` | `r6` | `r6` | `r6` | | | |
| **6** | | | `s4` | | `s5` | | | `9` | `3` |
| **7** | | | `s4` | | `s5` | | | | `10` |
| **8** | `s6` | | | `s11` | | | | | |
| **9** | `r1` | **`r1/s7`** | `r1` | `r1` | `r1` | `r1` | | | |
| **10** | `r3` | `r3` | `r3` | `r3` | `r3` | `r3` | | | |
| **11** | `r5` | `r5` | `r5` | `r5` | `r5` | `r5` | | | |

> **CONFLICTS (2):**
> * **State 2, lookahead `*`:** Shift/Reduce conflict (`reduce E -> T` vs `shift 7`)
> * **State 9, lookahead `*`:** Shift/Reduce conflict (`reduce E -> E + T` vs `shift 7`)
> 
> **Conclusion:** **NOT LR(0)** — Deterministic parsing is impossible due to shift/reduce conflicts.

---

### 5.2 Balanced Parentheses Grammar (`6 States` — True LR(0))

**Productions:** `(0)` $S' \to S$, `(1)` $S \to ( S )$, `(2)` $S \to x$

**Item Sets:**
```text
I0: S' -> . S        I2: S -> . ( S )     I4: S -> ( S . )
    S -> . ( S )         S -> ( . S )
    S -> . x             S -> . x         I5: S -> ( S ) .

I1: S' -> S .        I3: S -> x .
```

**LR(0) ACTION / GOTO Table:**

| State | `(` | `)` | `x` | `$` | $S$ |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **0** | `s2` | | `s3` | | `1` |
| **1** | | | | `acc` | |
| **2** | `s2` | | `s3` | | `4` |
| **3** | `r2` | `r2` | `r2` | `r2` | |
| **4** | | `s5` | | | |
| **5** | `r1` | `r1` | `r1` | `r1` | |

> **Result:** **No conflicts** — This grammar is **LR(0)**.

#### Parse Trace: `( ( x ) )`
| Step | Stack *(state symbol state ...)* | Input | Action |
| :---: | :--- | :--- | :--- |
| 1 | `0` | `( ( x ) ) $` | shift 2 |
| 2 | `0 ( 2` | `( x ) ) $` | shift 2 |
| 3 | `0 ( 2 ( 2` | `x ) ) $` | shift 3 |
| 4 | `0 ( 2 ( 2 x 3` | `) ) $` | reduce $S \to x$ |
| 5 | `0 ( 2 ( 2 S 4` | `) ) $` | shift 5 |
| 6 | `0 ( 2 ( 2 S 4 ) 5` | `) $` | reduce $S \to ( S )$ |
| 7 | `0 ( 2 S 4` | `) $` | shift 5 |
| 8 | `0 ( 2 S 4 ) 5` | `$` | reduce $S \to ( S )$ |
| 9 | `0 S 1` | `$` | **accept** |

**Status:** `ACCEPTED`

---

## 6. SLR(1) Parser (`slr1_parser.py`)

**Command:**
```bash
python3 slr1_parser.py
```

### 6.1 Expression Grammar (`12 States`)

**FOLLOW Sets Used for Reductions:**
* $\text{FOLLOW}(E) = \{ \$, \texttt{)}, \texttt{+} \}$
* $\text{FOLLOW}(T) = \{ \$, \texttt{)}, \texttt{*}, \texttt{+} \}$
* $\text{FOLLOW}(F) = \{ \$, \texttt{)}, \texttt{*}, \texttt{+} \}$

*(Item sets $I_0 \dots I_{11}$ are identical to Section 5.1.)*

**SLR(1) ACTION / GOTO Table:**

| State | `+` | `*` | `(` | `)` | `id` | `$` | $E$ | $T$ | $F$ |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **0** | | | `s4` | | `s5` | | `1` | `2` | `3` |
| **1** | `s6` | | | | | `acc` | | | |
| **2** | `r2` | `s7` | | `r2` | | `r2` | | | |
| **3** | `r4` | `r4` | | `r4` | | `r4` | | | |
| **4** | | | `s4` | | `s5` | | `8` | `2` | `3` |
| **5** | `r6` | `r6` | | `r6` | | `r6` | | | |
| **6** | | | `s4` | | `s5` | | | `9` | `3` |
| **7** | | | `s4` | | `s5` | | | | `10` |
| **8** | `s6` | | | `s11` | | | | | |
| **9** | `r1` | `s7` | | `r1` | | `r1` | | | |
| **10** | `r3` | `r3` | | `r3` | | `r3` | | | |
| **11** | `r5` | `r5` | | `r5` | | `r5` | | | |

> **Result:** **No conflicts** — Using $\text{FOLLOW}$ sets eliminates the LR(0) conflicts; the grammar is **SLR(1)**.

#### Parse Trace: `id + id * id`
| Step | Stack *(state symbol state ...)* | Input | Action |
| :---: | :--- | :--- | :--- |
| 1 | `0` | `id + id * id $` | shift 5 |
| 2 | `0 id 5` | `+ id * id $` | reduce $F \to \text{id}$ |
| 3 | `0 F 3` | `+ id * id $` | reduce $T \to F$ |
| 4 | `0 T 2` | `+ id * id $` | reduce $E \to T$ |
| 5 | `0 E 1` | `+ id * id $` | shift 6 |
| 6 | `0 E 1 + 6` | `id * id $` | shift 5 |
| 7 | `0 E 1 + 6 id 5` | `* id $` | reduce $F \to \text{id}$ |
| 8 | `0 E 1 + 6 F 3` | `* id $` | reduce $T \to F$ |
| 9 | `0 E 1 + 6 T 9` | `* id $` | shift 7 |
| 10 | `0 E 1 + 6 T 9 * 7` | `id $` | shift 5 |
| 11 | `0 E 1 + 6 T 9 * 7 id 5` | `$` | reduce $F \to \text{id}$ |
| 12 | `0 E 1 + 6 T 9 * 7 F 10` | `$` | reduce $T \to T * F$ |
| 13 | `0 E 1 + 6 T 9` | `$` | reduce $E \to E + T$ |
| 14 | `0 E 1` | `$` | **accept** |

**Status:** `ACCEPTED`

---

### 6.2 Pointer Assignment Grammar (`10 States` — Not SLR(1))

**Productions:**
`(0)` $S' \to S$, `(1)` $S \to L = R$, `(2)` $S \to R$, `(3)` $L \to * R$, `(4)` $L \to \text{id}$, `(5)` $R \to L$

**FOLLOW Sets:**
* $\text{FOLLOW}(S) = \{ \$ \}$
* $\text{FOLLOW}(L) = \{ \$, \texttt{=} \}$
* $\text{FOLLOW}(R) = \{ \$, \texttt{=} \}$

> **CONFLICT (1):**
> * **State 2, lookahead `=`:** Shift/Reduce conflict (`reduce R -> L` vs `shift 6`)
> * **Conflicting Items ($I_2$):** `S -> L . = R` and `R -> L .`
> 
> **Conclusion:** **NOT SLR(1)** — `=` is in $\text{FOLLOW}(R)$ because $S \to L = R \Rightarrow * R = R$, even though `=` cannot legitimately follow $R$ in this state.

---

## 7. LALR(1) Parser (`lalr1_parser.py`)

**Command:**
```bash
python3 lalr1_parser.py
```

### 7.1 Expression Grammar (`12 States`, merged from `22` LR(1) states)

**LALR(1) Item Sets:**
```text
I0:  E' -> . E , $                  I6:  E -> E + . T , $ / ) / +
     E -> . E + T , $ / +                T -> . T * F , $ / ) / * / +
     E -> . T , $ / +                    T -> . F , $ / ) / * / +
     T -> . T * F , $ / * / +            F -> . ( E ) , $ / ) / * / +
     T -> . F , $ / * / +                F -> . id , $ / ) / * / +
     F -> . ( E ) , $ / * / +
     F -> . id , $ / * / +          I7:  T -> T * . F , $ / ) / * / +
                                         F -> . ( E ) , $ / ) / * / +
I1:  E' -> E . , $                       F -> . id , $ / ) / * / +
     E -> E . + T , $ / +
                                    I8:  E -> E . + T , ) / +
I2:  E -> T . , $ / ) / +                F -> ( E . ) , $ / ) / * / +
     T -> T . * F , $ / ) / * / +
                                    I9:  E -> E + T . , $ / ) / +
I3:  T -> F . , $ / ) / * / +            T -> T . * F , $ / ) / * / +

I4:  E -> . E + T , ) / +           I10: T -> T * F . , $ / ) / * / +
     E -> . T , ) / +
     T -> . T * F , ) / * / +       I11: F -> ( E ) . , $ / ) / * / +
     T -> . F , ) / * / +
     F -> . ( E ) , ) / * / +
     F -> ( . E ) , $ / ) / * / +
     F -> . id , ) / * / +

I5:  F -> id . , $ / ) / * / +
```

*(The resulting LALR(1) ACTION/GOTO table and parse trace for `id + id * id` match the SLR(1) table and trace in Section 6.1 with **0 conflicts**.)*

---

### 7.2 Pointer Assignment Grammar (`10 States`, merged from `14` LR(1) states)

* **Result:** **No conflicts** — Unlike SLR(1), LALR(1) tracks exact context lookaheads and resolves the `S -> L = R` conflict.

#### Parse Trace: `* id = id`
| Step | Stack *(state symbol state ...)* | Input | Action |
| :---: | :--- | :--- | :--- |
| 1 | `0` | `* id = id $` | shift 4 |
| 2 | `0 * 4` | `id = id $` | shift 5 |
| 3 | `0 * 4 id 5` | `= id $` | reduce $L \to \text{id}$ |
| 4 | `0 * 4 L 7` | `= id $` | reduce $R \to L$ |
| 5 | `0 * 4 R 8` | `= id $` | reduce $L \to * R$ |
| 6 | `0 L 2` | `= id $` | shift 6 |
| 7 | `0 L 2 = 6` | `id $` | shift 5 |
| 8 | `0 L 2 = 6 id 5` | `$` | reduce $L \to \text{id}$ |
| 9 | `0 L 2 = 6 L 7` | `$` | reduce $R \to L$ |
| 10 | `0 L 2 = 6 R 9` | `$` | reduce $S \to L = R$ |
| 11 | `0 S 1` | `$` | **accept** |

**Status:** `ACCEPTED`

---

### 7.3 LR(1) vs. LALR(1) Counterexample Grammar (`13 States`, merged from `14`)

**Productions:**
`(0)` $S' \to S$, `(1)` $S \to a A d$, `(2)` $S \to b B d$, `(3)` $S \to a B e$, `(4)` $S \to b A e$, `(5)` $A \to c$, `(6)` $B \to c$

> **CONFLICTS (2):**
> * **State 6, lookahead `d`:** Reduce/Reduce conflict (`reduce A -> c` vs `reduce B -> c`)
> * **State 6, lookahead `e`:** Reduce/Reduce conflict (`reduce A -> c` vs `reduce B -> c`)
> * **Merged State ($I_6$):** `A -> c . , d / e` and `B -> c . , d / e`
> 
> **Conclusion:** **NOT LALR(1)** — Merging LR(1) states with identical cores combines lookaheads and introduces a reduce/reduce conflict.

---

## 8. CLR(1) Canonical LR Parser (`clr1_parser.py`)

**Command:**
```bash
python3 clr1_parser.py
```

### 8.1 Expression Grammar (`22 States`)

**CLR(1) Canonical Item Sets:**
```text
I0:  E' -> . E , $                  I11: E -> . E + T , ) / +
     E -> . E + T , $ / +                E -> . T , ) / +
     E -> . T , $ / +                    T -> . T * F , ) / * / +
     T -> . T * F , $ / * / +            T -> . F , ) / * / +
     T -> . F , $ / * / +                F -> . ( E ) , ) / * / +
     F -> . ( E ) , $ / * / +            F -> ( . E ) , ) / * / +
     F -> . id , $ / * / +               F -> . id , ) / * / +

I1:  E' -> E . , $                  I12: F -> id . , ) / * / +
     E -> E . + T , $ / +
                                    I13: E -> E + T . , $ / +
I2:  E -> T . , $ / +                    T -> T . * F , $ / * / +
     T -> T . * F , $ / * / +
                                    I14: T -> T * F . , $ / * / +
I3:  T -> F . , $ / * / +
                                    I15: E -> E + . T , ) / +
I4:  E -> . E + T , ) / +                T -> . T * F , ) / * / +
     E -> . T , ) / +                    T -> . F , ) / * / +
     T -> . T * F , ) / * / +            F -> . ( E ) , ) / * / +
     T -> . F , ) / * / +                F -> . id , ) / * / +
     F -> . ( E ) , ) / * / +
     F -> ( . E ) , $ / * / +       I16: F -> ( E ) . , $ / * / +
     F -> . id , ) / * / +
                                    I17: T -> T * . F , ) / * / +
I5:  F -> id . , $ / * / +               F -> . ( E ) , ) / * / +
                                         F -> . id , ) / * / +
I6:  E -> E + . T , $ / +
     T -> . T * F , $ / * / +       I18: E -> E . + T , ) / +
     T -> . F , $ / * / +                F -> ( E . ) , ) / * / +
     F -> . ( E ) , $ / * / +
     F -> . id , $ / * / +          I19: E -> E + T . , ) / +
                                         T -> T . * F , ) / * / +
I7:  T -> T * . F , $ / * / +
     F -> . ( E ) , $ / * / +       I20: T -> T * F . , ) / * / +
     F -> . id , $ / * / +
                                    I21: F -> ( E ) . , ) / * / +
I8:  E -> E . + T , ) / +
     F -> ( E . ) , $ / * / +

I9:  E -> T . , ) / +
     T -> T . * F , ) / * / +

I10: T -> F . , ) / * / +
```

**CLR(1) ACTION / GOTO Table:**

| State | `+` | `*` | `(` | `)` | `id` | `$` | $E$ | $T$ | $F$ |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **0** | | | `s4` | | `s5` | | `1` | `2` | `3` |
| **1** | `s6` | | | | | `acc` | | | |
| **2** | `r2` | `s7` | | | | `r2` | | | |
| **3** | `r4` | `r4` | | | | `r4` | | | |
| **4** | | | `s11` | | `s12` | | `8` | `9` | `10` |
| **5** | `r6` | `r6` | | | | `r6` | | | |
| **6** | | | `s4` | | `s5` | | | `13` | `3` |
| **7** | | | `s4` | | `s5` | | | | `14` |
| **8** | `s15` | | | `s16` | | | | | |
| **9** | `r2` | `s17` | | `r2` | | | | | |
| **10** | `r4` | `r4` | | `r4` | | | | | |
| **11** | | | `s11` | | `s12` | | `18` | `9` | `10` |
| **12** | `r6` | `r6` | | `r6` | | | | | |
| **13** | `r1` | `s7` | | | | `r1` | | | |
| **14** | `r3` | `r3` | | | | `r3` | | | |
| **15** | | | `s11` | | `s12` | | | `19` | `10` |
| **16** | `r5` | `r5` | | | | `r5` | | | |
| **17** | | | `s11` | | `s12` | | | | `20` |
| **18** | `s15` | | | `s21` | | | | | |
| **19** | `r1` | `s17` | | `r1` | | | | | |
| **20** | `r3` | `r3` | | `r3` | | | | | |
| **21** | `r5` | `r5` | | `r5` | | | | | |

> **Result:** **No conflicts** — Grammar is **CLR(1)**.

#### Parse Trace: `id + id * id`
| Step | Stack *(state symbol state ...)* | Input | Action |
| :---: | :--- | :--- | :--- |
| 1 | `0` | `id + id * id $` | shift 5 |
| 2 | `0 id 5` | `+ id * id $` | reduce $F \to \text{id}$ |
| 3 | `0 F 3` | `+ id * id $` | reduce $T \to F$ |
| 4 | `0 T 2` | `+ id * id $` | reduce $E \to T$ |
| 5 | `0 E 1` | `+ id * id $` | shift 6 |
| 6 | `0 E 1 + 6` | `id * id $` | shift 5 |
| 7 | `0 E 1 + 6 id 5` | `* id $` | reduce $F \to \text{id}$ |
| 8 | `0 E 1 + 6 F 3` | `* id $` | reduce $T \to F$ |
| 9 | `0 E 1 + 6 T 13` | `* id $` | shift 7 |
| 10 | `0 E 1 + 6 T 13 * 7` | `id $` | shift 5 |
| 11 | `0 E 1 + 6 T 13 * 7 id 5` | `$` | reduce $F \to \text{id}$ |
| 12 | `0 E 1 + 6 T 13 * 7 F 14` | `$` | reduce $T \to T * F$ |
| 13 | `0 E 1 + 6 T 13` | `$` | reduce $E \to E + T$ |
| 14 | `0 E 1` | `$` | **accept** |

**Status:** `ACCEPTED`

---

### 8.2 Additional CLR(1) Verification Cases

#### Case A: Pointer Assignment Grammar (`14 States` — SLR fails, CLR succeeds)
* **Result:** **No conflicts** — Grammar is **CLR(1)**.
* **Input:** `* id = id` $\implies$ **Status:** `ACCEPTED` *(11 steps)*

| Step | Stack *(state symbol state ...)* | Input | Action |
| :---: | :--- | :--- | :--- |
| 1 | `0` | `* id = id $` | shift 4 |
| 2 | `0 * 4` | `id = id $` | shift 5 |
| 3 | `0 * 4 id 5` | `= id $` | reduce $L \to \text{id}$ |
| 4 | `0 * 4 L 7` | `= id $` | reduce $R \to L$ |
| 5 | `0 * 4 R 8` | `= id $` | reduce $L \to * R$ |
| 6 | `0 L 2` | `= id $` | shift 6 |
| 7 | `0 L 2 = 6` | `id $` | shift 12 |
| 8 | `0 L 2 = 6 id 12` | `$` | reduce $L \to \text{id}$ |
| 9 | `0 L 2 = 6 L 9` | `$` | reduce $R \to L$ |
| 10 | `0 L 2 = 6 R 10` | `$` | reduce $S \to L = R$ |
| 11 | `0 S 1` | `$` | **accept** |

#### Case B: Non-LALR(1) Grammar (`14 States` — LALR fails, CLR succeeds)
* **Result:** **No conflicts** — Keeping separate states preserves distinct lookaheads (`d` vs `e`), proving the grammar is **CLR(1)**.
* **Input:** `a c d` $\implies$ **Status:** `ACCEPTED` *(6 steps)*

| Step | Stack *(state symbol state ...)* | Input | Action |
| :---: | :--- | :--- | :--- |
| 1 | `0` | `a c d $` | shift 2 |
| 2 | `0 a 2` | `c d $` | shift 6 |
| 3 | `0 a 2 c 6` | `d $` | reduce $A \to c$ |
| 4 | `0 a 2 A 4` | `d $` | shift 10 |
| 5 | `0 a 2 A 4 d 10` | `$` | reduce $S \to a A d$ |
| 6 | `0 S 1` | `$` | **accept** |