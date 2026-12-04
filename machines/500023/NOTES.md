# Machine 500023

`1RB3LA4LA0RB5LA2RA_2LA---0LB1RA4RB3LA`

**Empirical.** No halt in 3e10 plain steps (state A, head 44, span -22..76). Width ~ 3.39 log2(t) - 12.7. Left-edge tape `0 3^n S`; left extension times x2 for 12 events (3, 8, 19, 34, ..., 10,142) then irregular. Carry transitions B0/B2/B4/B5 fire only ~log t times; halt = B reading 1 (never a 1 right of the head in 3e9 steps). No rule.

* Left-edge arrivals show `0 3^n S` (S a short mix of 2..5), n = 24, 30, 32, 38, 42, 44, 46, 56, 58 at left extensions 14..22. Right extensions come in bursts after some left extensions, the gaps doubling per cell.
* One cycle: A sweeps right over `3^n` writing `1 1 0 1 0 1 ...`, a counter step in the 3/4/5 region (B0, B2, B4, B5), then A1->3L sweeps back restoring 3s while the 1-prefix grows.
* Only about 99 cells of tape have been used in 3e10 steps, so a bounded run is weak evidence here too.

Not done / open: A return map on (n, S) or a word-level macro map (500020 template); proof of the gate invariants; nearest halting words off the orbit; RepWL / FAR; accelerator beyond 1e12. Halt = B reading 1.
