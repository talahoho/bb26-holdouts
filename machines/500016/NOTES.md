# Machine 500016

`1RB3RA4LB---1LB2LB_2LA2RB5RB4RB3LA1LA`

**Empirical.** No halt in 3e10 plain steps (span -164,675..62,690). Right turning point +1 per cycle is the only exact regularity; edge-extension times fit no polynomial or exponential law. No rule, no proof.

* Behaviour: three zones; an inner bouncer extends the right frontier by one cell per cycle (cycle ~4.7x steps, 10,300 at x = 2200) and returns to cell -43..1; at pseudo-random x the head instead stays 4e4..4.9e7 steps in the left zone, which extends the left edge. Left-extension gaps show a short-range 1, 19, 1, 279 pattern.
* Evidence: 3e10 plain steps (128 s), 62,690 right and 164,675 left extensions; re-run 3e9 steps with tools/fast.c-equivalent: span -44,212..17,762, head -19,904, state B.
* Not done: macro rules, Lean, decider pass beyond the history-free n-gram tool.

Not done / open: Decode the period-12 right tail and prove the inner bounce x -> x+1; characterise the excursion trigger; an accelerator to test beyond 1e12 (a late halt is not excluded: 500013 halts at 3.4e9). Halt = A reading 3.
