# Machine 500022

`1RB3RA1LB1RB5RA---_2LA4RA0LB2LB0RB1LA`

**Empirical.** No halt in 1e10 plain steps (head 19,760, span -29,465..79,351). Width = 1.087 sqrt(t) at every scale from 1e4 to 3e9; n-th right extension at t ~ 1.59 n^2, left at t ~ 11.5 n^2 (averages only). No exact law, no rule.

* Left part (t = 2e5): a mix of `1 4`, `3^k`, `5 3^2`, `1 0^k 4 3` blocks; right part a periodic `1 0 1 0 ...` region with sparse 2s. Head turns: runs of sweeps of constant length 41 whose left turning point drifts right by 2 per ~500 steps, interleaved with irregular sweeps of 30-46 cells.
* Not a plain bouncer (stalls, jitter). Not done: decoded rule, nearest halting words off the orbit, Lean.

Not done / open: Decode the two-level structure (periodic `1 0 1 0 ...` right region plus mixed middle) and the cause of the multi-million-step stalls; look for a counter inside the bouncer; decider pass (RepWL / bouncer / n-gram with history: the repo n-gram with history is undecided). Halt = A reading 5.
