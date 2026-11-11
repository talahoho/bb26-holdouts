# Stage 2 (deciders): machine 500051

`1RB3RB3RA---5RB0LA_2LA2RB1LB4LB5RB0LB`

**Proved.** Proved non-halting by bcps_h b=10 n=3 hist=1 lru=False; certificate re-checked independently: closed: b=10 n=3 history=1, 122261 contexts, 1419+3854 n-grams, 822 symbols, 778 blocks, no halting context

| decider | parameters | result | secs |
|---|---|---|---|
| bcps_h | b=6 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.011 |
| bcps_h | b=6 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.023 |
| bcps_h | b=6 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.01 |
| bcps_h | b=6 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.185 |
| bcps_h | b=6 n=3 hist=2 lru=False | LIMIT | 1.04 |
| bcps_h | b=6 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.046 |
| bcps_h | b=7 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.135 |
| bcps_h | b=7 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.031 |
| bcps_h | b=7 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.026 |
| bcps_h | b=7 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.091 |
| bcps_h | b=7 n=3 hist=2 lru=False | LIMIT | 0.805 |
| bcps_h | b=7 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.544 |
| bcps_h | b=8 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.514 |
| bcps_h | b=8 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.017 |
| bcps_h | b=8 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.075 |
| bcps_h | b=8 n=3 hist=1 lru=False | LIMIT | 0.768 |
| bcps_h | b=8 n=3 hist=2 lru=False | LIMIT | 1.21 |
| bcps_h | b=8 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.78 |
| bcps_h | b=10 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.02 |
| bcps_h | b=10 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.054 |
| bcps_h | b=10 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.432 |
| bcps_h | b=10 n=3 hist=1 lru=False | PROVED_NONHALT | 0.587 |
