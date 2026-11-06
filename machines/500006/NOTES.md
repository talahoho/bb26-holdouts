# Machine 500006

`1RB3LB5LA5LB2RA3RA_2LA2LB4RB1RA0LB---`

**Proved (certificate, block-DFA closure: block size 2, count cap 2, modulus 2, history 3+1 runs; 346 automaton states, 15,567 tuples, 14 blocks).** The earlier empirical notes follow. No halt in 9.6e11 steps (validated sweep-skipping accelerator, not stored). Width ~ sqrt(n/2); right edge reaches p at n ~ 2p^2 with deviations ~4 p log2 p. No exact law, no proof.

* Width grows like sqrt(n/2) on both sides (bouncer, not an exponentially sparse counter).
* Right edge reaches cell p at n ~ 2 p^2, deviations of size about 4 p log2 p; gaps between right extensions are 8k plus a ruler-like term (25, 25, 51, 45, 87, 95, 81, 165, ...). Plain regressions on p, popcount, bit length, trailing zeros do not fit exactly.
* At each left-end visit the tape is `1 <markers> (35)^m 5 2`, m += 2 per visit. The leading marker pair (a odd, b even) enumerates a triangular order (1,2),(3,2),(1,4),(5,2),(3,4),(1,6),...; a defect is added at the end of each diagonal, so defects behave like a nested counter.
* Evidence: plain C 3e9 steps (about 60 s); a period-2 run-length macro machine reached 9.6e11 steps in 110 s, validated cell for cell against plain stepping at n = 777, 5000, 40000, 150000, 600000, 1500000. Its source is not stored.
* Not done: any rule or proof. A bounded Lean check (50,000,000 steps, native_decide) existed in the original repo and is not stored.

Not done / open: Exact sweep rules for the periodic regions and the prefix counter (growth law); a Lean proof of the certificate. Halt = B reading 5.