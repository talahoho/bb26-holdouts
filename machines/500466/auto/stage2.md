# Stage 2 (deciders): machine 500466

`1RB3RA1LA2LA2RB5RA_2LA4LA0RA5LA3LA---`

**Proved.** Proved non-halting by bcps_h b=4 n=3 hist=12 lru=True; certificate re-checked independently: closed: b=4 n=3 history=12 LRU, 156628 contexts, 597+12959 n-grams, 818 symbols, 150 blocks, no halting context

| decider | parameters | result | secs |
|---|---|---|---|
| bcps_h | b=1 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=1 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=1 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=1 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=1 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=1 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.002 |
| bcps_h | b=2 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=2 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=2 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=2 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=2 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=2 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.002 |
| bcps_h | b=3 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=3 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=3 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.002 |
| bcps_h | b=3 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.003 |
| bcps_h | b=3 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.024 |
| bcps_h | b=3 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.007 |
| bcps_h | b=4 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=4 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=4 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.121 |
| bcps_h | b=4 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.009 |
| bcps_h | b=4 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.006 |
| bcps_h | b=4 n=3 hist=12 lru=True | PROVED_NONHALT | 0.468 |
