# Stage 2 (deciders): machine 500203

`1RB3RB1LA5LA3RA0LA_2LA3RA3LB4RB---3RA`

**Proved.** Proved non-halting by bcps_h b=4 n=3 hist=12 lru=True; certificate re-checked independently: closed: b=4 n=3 history=12 LRU, 17680 contexts, 235+5295 n-grams, 479 symbols, 93 blocks, no halting context

| decider | parameters | result | secs |
|---|---|---|---|
| bcps_h | b=1 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=1 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=1 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.022 |
| bcps_h | b=1 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=1 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=1 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.03 |
| bcps_h | b=2 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.002 |
| bcps_h | b=2 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=2 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.038 |
| bcps_h | b=2 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.01 |
| bcps_h | b=2 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.019 |
| bcps_h | b=2 n=3 hist=12 lru=True | LIMIT | 0.866 |
| bcps_h | b=3 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.002 |
| bcps_h | b=3 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.009 |
| bcps_h | b=3 n=2 hist=12 lru=True | LIMIT | 0.629 |
| bcps_h | b=3 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.033 |
| bcps_h | b=3 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.07 |
| bcps_h | b=3 n=3 hist=12 lru=True | LIMIT | 0.6 |
| bcps_h | b=4 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.007 |
| bcps_h | b=4 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.024 |
| bcps_h | b=4 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.031 |
| bcps_h | b=4 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.177 |
| bcps_h | b=4 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.005 |
| bcps_h | b=4 n=3 hist=12 lru=True | PROVED_NONHALT | 0.04 |
