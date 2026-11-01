# Machine 500017

`1RB3LB2RA4RA3LA3LB_2LA3RA3RB2LB5LA---`

**Empirical.** No halt in 3e10 plain steps (head 880, span -2,168..8,837). Extension times fit no quasi-polynomial law (5,185 events, strides <= 400). At left extensions the tape is `0 2^a 3^b 2^3`; one regime obeys a -> 2a+4, b -> b-a-2 (19 of 61 consecutive pairs).

* Left extensions in pairs; gaps roughly 15-18 p^2. A round: a long sweep to ~195-218, a `3->4 / 4->3 5` conversion pass with period 11-12 per cell, and an inner loop moving `2^j` across a `3^i` block; ~1,200 turns per round at p = -62.
* Examples (p; a, b): (-60; 126, 142), (-62; 256, 14), (-64; 204, 87), (-68; 26, 288), (-100; 482, 1), (-104; 42, 488). One regime: (26,288) -> (56,260) -> (116,202) -> (236,84); resets when b < a+2 are undecoded.
* Not done: round cost, macro rules, Lean.

Not done / open: Exact cost and result of one round as a function of (a, b, tail); classify the regimes; a rule-based accelerator beyond 1e11 steps. Halt = B reading 5 (5s occur only as transient markers erased by A).
