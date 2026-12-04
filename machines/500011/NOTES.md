# Machine 500011

`1RB0RA3LB0LA---5RB_2LA5RB1RB4LB3RB4LA`

**Partial formal.** Conditional theorem proved in Lean here (not_halts_of_rules): Rule1 and Rule2 for all j imply non-halting. Both rules hold for j<=12 (native_decide) and in simulation; neither is proved for all j.

* With the head on the blank right of the word in state B the tape alternates between X(j) = `1 5^j 1^(j+1)` and Y(m) = `1 5 3^m`. From the blank tape, 10 steps reach Y(1).
* Why Rule2 is hard: the leg runs a prefix-independent process M(i,a) on `1 5^i 0^a 2`; each pass spawns a nested sub-instance with a sentinel 2 that stays behind (a stack).
* Lean (`proof/BB26_500011.lean`, 131 lines): proves `not_halts_of_rules`; `rule1_upto` / `rule2_upto` are native_decide checks for j = 1..12 (axiom Lean.ofReduceBool in those checks only).

Not done / open: Prove Rule1 (sweep lemmas, as for 500009) and Rule2 (nested process M(i,a) in the exponential leg) for all j. Halt = A reading 4.
