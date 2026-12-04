# Machine 500000
`1RB4RA4RB4RB3LA2LA_2LB3LA5LA0RA2LB---`

Source: claude/README.md and claude/build.py.

## Claim
Non-halting is claimed PROVED in Lean (`not_halts`, fully proved; exact timed version BB26_500000_timed.lean plus an untimed BB26_500000.lean; no native_decide in the final theorem). The Lean source is NOT stored anywhere available, so here the status is Proved with basis lean-missing: unverified in this repo.

## Mechanism
- Nested counter, doubly exponential, Hanoi-type recursion.
- Four region operations alpha, beta, gamma, delta, with parity-dependent recursions.
- Stages j_s = 2^(s+1) - 1; total time ns(s+1) = ns(s) + Tst(2^(s+1) - 1).
- Key formula: 3*Tst(r+1) + 11 = 32*4^r + 3r.
- ns(1..4) = 10, 179, 43872, 2863355413 (from a big-integer accelerator, accel.py).

## Evidence
- Lean proof (claimed, not reproducible here).
- ops.py validated the region lemmas on random contexts (script not stored).
- accel.py gives exact step counts for any stage.

## Not done / caveats
- Nothing is open mathematically according to the notes ('open: none').
- Lean source, accel.py and ops.py are not stored; the proof cannot be rechecked from this repo. The README's axioms statement for this machine is only 'no native_decide in the final theorem'.
