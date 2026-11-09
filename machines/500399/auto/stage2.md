# Stage 2 (deciders): machine 500399

`1RB3LB2RA5RB4LB---_2LA4RB3LB0LB5RA1LB`

**Proved.** Proved non-halting by bcps_h b=6 n=3 hist=12 lru=True; certificate re-checked independently: closed: b=6 n=3 history=12 LRU, 13660 contexts, 1119+4299 n-grams, 1877 symbols, 589 blocks, no halting context

| decider | parameters | result | secs |
|---|---|---|---|
| bcps_h | b=1 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=1 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=1 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=1 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.003 |
| bcps_h | b=1 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.003 |
| bcps_h | b=1 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.035 |
| bcps_h | b=2 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=2 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=2 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.016 |
| bcps_h | b=2 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.006 |
| bcps_h | b=2 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.007 |
| bcps_h | b=2 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.014 |
| bcps_h | b=3 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=3 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.002 |
| bcps_h | b=3 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.004 |
| bcps_h | b=3 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.007 |
| bcps_h | b=3 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.006 |
| bcps_h | b=3 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.008 |
| bcps_h | b=4 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=4 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.002 |
| bcps_h | b=4 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.004 |
| bcps_h | b=4 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.004 |
| bcps_h | b=4 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.009 |
| bcps_h | b=4 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.073 |
| bcps_h | b=5 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.002 |
| bcps_h | b=5 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=5 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.003 |
| bcps_h | b=5 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.015 |
| bcps_h | b=5 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.054 |
| bcps_h | b=5 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.055 |
| bcps_h | b=6 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.003 |
| bcps_h | b=6 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.005 |
| bcps_h | b=6 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.012 |
| bcps_h | b=6 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.026 |
| bcps_h | b=6 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.015 |
| bcps_h | b=6 n=3 hist=12 lru=True | PROVED_NONHALT | 0.048 |
