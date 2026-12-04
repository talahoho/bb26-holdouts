# Stage 2 (deciders): machine 500497

`1RB2LA4LB4RA1RA0RA_1LA3RA1RB---5LA0LA`

**Proved.** Proved non-halting by bcps_h b=8 n=3 hist=12 lru=True; certificate re-checked independently: closed: b=8 n=3 history=12 LRU, 25834 contexts, 1240+15224 n-grams, 3923 symbols, 2229 blocks, no halting context

| decider | parameters | result | secs |
|---|---|---|---|
| bcps_h | b=6 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.024 |
| bcps_h | b=6 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.161 |
| bcps_h | b=6 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.011 |
| bcps_h | b=6 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.549 |
| bcps_h | b=6 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.608 |
| bcps_h | b=6 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.57 |
| bcps_h | b=7 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.043 |
| bcps_h | b=7 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.052 |
| bcps_h | b=7 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.122 |
| bcps_h | b=7 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.518 |
| bcps_h | b=7 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.094 |
| bcps_h | b=7 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 1.086 |
| bcps_h | b=8 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.04 |
| bcps_h | b=8 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.265 |
| bcps_h | b=8 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.249 |
| bcps_h | b=8 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.257 |
| bcps_h | b=8 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.221 |
| bcps_h | b=8 n=3 hist=12 lru=True | PROVED_NONHALT | 0.117 |
