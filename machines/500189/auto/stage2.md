# Stage 2 (deciders): machine 500189

`1RB3RA4LB---0RB4LB_2LB3RA1RA2LA5RA4LB`

**Proved.** Proved non-halting by bcps_h b=4 n=2 hist=12 lru=True; certificate re-checked independently: closed: b=4 n=2 history=12 LRU, 76688 contexts, 8462+5068 n-grams, 2381 symbols, 57 blocks, no halting context

| decider | parameters | result | secs |
|---|---|---|---|
| bcps_h | b=1 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=1 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=1 n=2 hist=12 lru=True | LIMIT | 0.746 |
| bcps_h | b=1 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=1 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=1 n=3 hist=12 lru=True | LIMIT | 0.498 |
| bcps_h | b=2 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=2 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=2 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=2 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.002 |
| bcps_h | b=2 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.004 |
| bcps_h | b=2 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.379 |
| bcps_h | b=3 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=3 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=3 n=2 hist=12 lru=True | LIMIT | 0.529 |
| bcps_h | b=3 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.003 |
| bcps_h | b=3 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.01 |
| bcps_h | b=3 n=3 hist=12 lru=True | LIMIT | 0.599 |
| bcps_h | b=4 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=4 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.002 |
| bcps_h | b=4 n=2 hist=12 lru=True | PROVED_NONHALT | 0.428 |
