# Stage 2 (deciders): machine 500393

`1RB5RB4RA0LB1LA1LA_2LB3LA5LB0RA---1LA`

**Proved.** Proved non-halting by bcps_h b=10 n=3 hist=12 lru=True; certificate re-checked independently: closed: b=10 n=3 history=12 LRU, 72917 contexts, 3116+7778 n-grams, 4279 symbols, 2021 blocks, no halting context

| decider | parameters | result | secs |
|---|---|---|---|
| bcps_h | b=6 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.005 |
| bcps_h | b=6 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.013 |
| bcps_h | b=6 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.011 |
| bcps_h | b=6 n=3 hist=1 lru=False | LIMIT | 0.775 |
| bcps_h | b=6 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.112 |
| bcps_h | b=6 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.385 |
| bcps_h | b=7 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.355 |
| bcps_h | b=7 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.251 |
| bcps_h | b=7 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.074 |
| bcps_h | b=7 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.027 |
| bcps_h | b=7 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.127 |
| bcps_h | b=7 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.37 |
| bcps_h | b=8 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.093 |
| bcps_h | b=8 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.034 |
| bcps_h | b=8 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.261 |
| bcps_h | b=8 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.352 |
| bcps_h | b=8 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.371 |
| bcps_h | b=8 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.131 |
| bcps_h | b=10 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.054 |
| bcps_h | b=10 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.121 |
| bcps_h | b=10 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.153 |
| bcps_h | b=10 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.04 |
| bcps_h | b=10 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.791 |
| bcps_h | b=10 n=3 hist=12 lru=True | PROVED_NONHALT | 0.293 |
