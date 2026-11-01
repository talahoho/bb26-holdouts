# Machine 500009

`1RB3RA4LB1LA5LB0RA_2LA5LA---5LA3RB1RB`

**Proved.** Proved non-halting in Lean (never_halts, axioms propext and Quot.sound only, compiled here with Lean 4.15.0). E m -> E (m+1) in exactly 16m^2+44m+22 steps for all m; the left edge reaches -j at (4j^3+21j^2+8j-3[j odd])/6.

* Configuration E m: state A on a blank, tape to its right `1^(3m-1) 2 5^m`. One macro-step E m -> E (m+1) is two rounds: an alpha round (8m^2+18m+6 steps) ending in `1^(3m+1) 5 4 5^m`, and a beta round (8m^2+26m+16 steps) ending in E (m+1). Total 16m^2+44m+22.
* Each round: a level-1 chain (`Al a (3j+1) c -> Be1 (a+2j+1) (c+j)` in 6j^2+18j+7 steps), a right sweep, a level-2 chain (`X a p q j -> X a (p-2) (q+1) (j+1)` in 4q+7 steps each), a parity-dependent exit (exit_odd / exit_even) and a final sweep.
* Proof: `proof/BB26_500009.lean`, 444 lines, every lemma for symbolic parameters by induction over sweep lemmas (AR1, AL, BR5, BAL). Compiles here (Lean 4.15.0), `#print axioms never_halts` = propext, Quot.sound. No sorry, no native_decide.
* Reproduce: `cd machines/500009/proof && lean BB26_500009.lean`; `python3 tools/leancheck.py machines/500009/proof/BB26_500009.lean 500009`.

Not done / open: Nothing open for non-halting.
