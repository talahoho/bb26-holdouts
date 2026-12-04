# Machine 500012

`1RB5RB0RB1LB2RA4RB_0LB2RB3LA4LA1RB---`

**Partial formal.** Conditional theorem proved in Lean here (not_halts_of_rules, axioms propext and Quot.sound): Rule1 (all m) and Rule2 (all even k) imply non-halting. Rules exact by simulation (m<=24, k<=22) and Lean-checked (m<=13, j<=8); not proved for all parameters.

* **Correction on record:** an earlier pass used a hand-typed string with `1RA` for `1RB` in one transition; the proof it produced belonged to that wrong machine and was withdrawn. Strings are now only copied from the list.
* Tape stays about 24 cells wide. At right extension p the tape is `2^(2p-2) 1` (head on the blank to its right, state B); at left extension q it is `3 1^(2q-2)` (head on the blank to its left, state A). Extensions interleave R1 < L1 < R2 < L2 < ..., times grow by 3 + 2 sqrt 2 each.
* R(p) = 1, 18, 141, 910, 5465, 32106, ...; L(q) = 5, 80, 541, 3288, 19381, ... (P Pell, Q companion Pell, H = Q/2).
* Parity gate: odd k halts, the orbit uses only even k.
* Lean (`proof/BB26_500012.lean`): `not_halts_of_rules`; native_decide checks Rule1 for m = 0..13, Rule2 for j = 0..8 and that Yc 1, 3, 5 halt.

Not done / open: Prove Rule1 (all m) and Rule2 (all even k): a two-branch Pell-type recursion f(m+2) = 2f(m+1) + f(m) + 2m + 12. Halt = B reading 5.
