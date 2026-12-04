# Stage 2 (deciders): machine 500489

`1RB0LA3LB2RA5RB---_2LB2RA0RB4LA3RB1RB`

**Proved.** Proved non-halting by bcps_h b=2 n=3 hist=12 lru=True; certificate re-checked independently: closed: b=2 n=3 history=12 LRU, 4279 contexts, 1408+369 n-grams, 444 symbols, 25 blocks, no halting context

| decider | parameters | result | secs |
|---|---|---|---|
| bcps_h | b=1 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=1 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=1 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=1 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=1 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=1 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.002 |
| bcps_h | b=2 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=2 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=2 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=2 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=2 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=2 n=3 hist=12 lru=True | PROVED_NONHALT | 0.011 |
