# Machine 500015

`1RB3LA5RA1RA5RB2LA_2LB1LA4LA3RB---2RA`

**Proved.** Proved non-halting in Lean (never_halts, axioms propext and Quot.sound, compiled here). Cc r (state A on a blank with `3^(r+3) (2 2 3 2 3)^r 2` to its right) reaches Cc (r+1) in exactly 6r^2+40r+51 steps; the left edge reaches -q at 2q^3-q^2-16q+16 (q>=3).

* Tape at every left extension: `0 3^q (22323)^(q-3) 2`, A on the leftmost blank. Thirteen steps from the blank tape reach Cc 0.
* Mechanism: A sweeping right over unprocessed cells writes 3->1, 2->5; sweeping left over processed cells undoes it, except at the ends: the left end is a walker (one cell further left per bounce), the right end a marker 4 jumping 5 cells along the periodic word per bounce (10-step zig-zag). Bounce i costs 12i+21 steps; a round is a chain of bounces plus three end-of-word bounces.
* Lean: list-model sweeps AR/AL, fixed-length lemmas ZIG, HEND, H2, bounce, chain, end1..end3, round, orbit, never_halts. Reproduce: `cd machines/500015/proof && lean BB26_500015.lean`.

Not done / open: Nothing open for non-halting.
