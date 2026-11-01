# Machine 500004
`1RB3LA4LA5RA1RB4LB_2LA3RA---1RA1RB0LA`

Source: claude/README.md and claude/build.py. Halt is state B reading 2.

## Mechanism
Let `Cn a Z` = state A, head on a blank cell, tape to its right `(0 4 4 4 3 3)^a Z 4^b 3 2`, with b = 2a+3 if Z = 0 and b = 2a-1 if Z = 2.
- Rule1: `Cn a 0` -> `Cn (a+1) 2` in exactly 96*2^a - 37 steps.
- Rule2: `Cn a 2` -> `Cn a 0` in exactly 72*2^a - 35 steps (a >= 2).
- 207 steps from the blank tape reach `Cn 1 0`.
- Roadmap: Rule1 is five excursions of 24*2^a-23, 24*2^a-20a-21, 20a-13, 48*2^a-20a-53, 20a-13 steps (checked a = 2..4); a Hanoi recursion t0(a) = 2*t0(a-1) + 37 is expected.

## Evidence
- Exact simulation of both rules for a = 1..10 (sw.py).
- Lean (claimed, file not stored): conditional theorem `not_halts_of_rules` (rules for all a imply never halts), and the rules checked by native_decide for a <= 16 (axiom Lean.ofReduceBool for those checks).
- No halt in 3e9 plain steps (build.py).

## Status
Partial formal, basis lean-missing.

## Not done
- The rules for all a (the five-excursion lemmas in Lean).
- Lean file and scripts are not stored, so nothing here can be rerun.
