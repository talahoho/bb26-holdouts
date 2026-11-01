# Machine 500019

`1RB0RB3LB2RA0RB3RB_2LA5RA3LA4LB0RB---`

**Proved.** Proved non-halting in Lean (never_halts, axioms propext and Quot.sound, compiled here). The proof is step-count free (reachability Rch), so the time laws are empirical: R(2^k) = 3*4^k-4, right gaps 3n+5 (n even), 3n+4+3*4^v2(n-1) (n odd), exact for n<=4094.

* Counter word: digit t contributes `0^(2^t)` if bit t of c is 0 and `2^(2^(t+1))` if it is 1. Arrival state MS c = `0^(c+1) 5 W(c)`, head on a blank in state B. An increment is an even round (zone sweep 5k-3 steps, finishing sweep k+4) or an odd round (zone sweep, block sweep turning 2^(w+1) twos into threes, replay, finishing sweep k+5).
* The replay: inside the swept 3-block the machine re-executes its own run from a blank tape: 4 prelude steps, 2^w - 1 increments and one final even round, 3x^2-x+1 steps in total. Proved by strong induction on w.
* Lean structure: Rch, sweeps BS, SW, Zc/ZN, Efin/Eround, O4; counter-word algebra LA, LA_succ, LA_ones, LA_ext; RepQ, Oround, IncT, Chain, Replay; zero-padding relation PdL for the blank-tape orbit; orbit, prologue, never_halts. 541 lines.
* Reproduce: `cd machines/500019/proof && lean BB26_500019.lean`.

Not done / open: Optional: Lean proofs of the exact time laws.
