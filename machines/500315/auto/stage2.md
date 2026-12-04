# Stage 2 (deciders): machine 500315

`1RB2LB4LA5LB3RB0RA_2LA4RB3LB2RA0RA---`

**Proved.** Proved non-halting by bcps_h b=2 n=3 hist=12 lru=True; certificate re-checked independently: closed: b=2 n=3 history=12 LRU, 74396 contexts, 2561+2166 n-grams, 481 symbols, 30 blocks, no halting context

| decider | parameters | result | secs |
|---|---|---|---|
| bcps_h | b=1 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=1 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=1 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.011 |
| bcps_h | b=1 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=1 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=1 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.046 |
| bcps_h | b=2 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=2 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=2 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.029 |
| bcps_h | b=2 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.005 |
| bcps_h | b=2 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.018 |
| bcps_h | b=2 n=3 hist=12 lru=True | PROVED_NONHALT | 0.261 |
