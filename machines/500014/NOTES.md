# Machine 500014

`1RB3RB---0LB5LA5RA_2LA4LB4LA5RA1RB4RB`

**Proved.** Proved non-halting in Lean (never_halts, axioms propext and Quot.sound, compiled here). X(p) = `5^(p-1) 1^(2p-1)` (head on the blank to its right, state B) reaches X(p+1) in exactly 6p^2+6p+5 steps, so X(p) is first reached at step 2p^3+3p-4.

* Configuration X p: state B on a blank, to its left `1^(2p-1)` then `5^(p-1)`. One step from the blank tape reaches X 1; X 1 -> X 2 takes 17 steps.
* Round X p -> X (p+1): a chain of p-1 pairs of cycles (type I over a 5, type II over a 4, each 2k+3 steps, k the length of the 1-block, falling by one per pair) = (p-1)(6p+4) steps; an end phase Ph2 (2p+7 steps, plants a 3); Ph3 (6p+2 steps, rebuilds `5^p 1^(2p+1)`). Total 6p^2+6p+5.
* Lean: sweeps BL1, BR4, ACONV; cycles Cyc4, CycI, CycII; Pair, Chain; Ph2, Ph3; round, orbit, never_halts. Mutating one transition makes the file fail to compile (earlier notes).
* Reproduce: `cd machines/500014/proof && lean BB26_500014.lean`.

Not done / open: Nothing open for non-halting.
