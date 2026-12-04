# Stage 2 (deciders): machine 500496

`1RB3RA4LA2LA5LB---_2LA2LB1RB0RB1RA0LA`

**Proved.** Proved non-halting by bcps_h b=3 n=2 hist=12 lru=True; certificate re-checked independently: closed: b=3 n=2 history=12 LRU, 38845 contexts, 3361+4227 n-grams, 1572 symbols, 41 blocks, no halting context

| decider | parameters | result | secs |
|---|---|---|---|
| bcps_h | b=1 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=1 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=1 n=2 hist=12 lru=True | LIMIT | 0.789 |
| bcps_h | b=1 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=1 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=1 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.119 |
| bcps_h | b=2 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=2 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=2 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 1.089 |
| bcps_h | b=2 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.008 |
| bcps_h | b=2 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=2 n=3 hist=12 lru=True | LIMIT | 0.704 |
| bcps_h | b=3 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.004 |
| bcps_h | b=3 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.018 |
| bcps_h | b=3 n=2 hist=12 lru=True | PROVED_NONHALT | 0.22 |
