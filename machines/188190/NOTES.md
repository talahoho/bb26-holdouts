# Machine 188190
`1RB2RB---4LA3RA3LA_1LB2LA3RB5RB2LB4RB`

Source: claude/README.md and claude/build.py. Note: the id 188190 is a 0-based index; the machine is on line 188191 (1-based) of the full list. String copied from the project docs, equal in README table and build.py.

## Mechanism
The machine performs a macro-step b -> b XOR shift(b): the tape holds successive rows of Pascal's triangle mod 2 (rule 90, Sierpinski). The time per macro-step grows with the row.
- model.py = pass transducers; closed.py = closed forms for each pass; chk.c = check of the closed forms up to m=12000 (all stored nowhere now).

## Evidence
- Closed forms per pass verified to m=12000: exact, but a finite check.
- Lean (claimed, file not stored): machine model, first 400 macro-steps, and no halt in 30000 steps, via native_decide (axiom Lean.ofReduceBool).

## Status
Partial formal, basis lean-missing. The all-m statement is not proved.

## Not done
- All-m Lean lemmas: pass lemmas by list induction, and the orbit covering argument.
- The original scripts and the Lean file are not stored in the project.
