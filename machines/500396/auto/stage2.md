# Stage 2 (deciders): machine 500396

`1RB---4RA2LB4LA2LB_2LB2LA3RB4RA5LB0RB`

**Proved.** Proved non-halting by bcps_h b=1 n=3 hist=12 lru=True; certificate re-checked independently: closed: b=1 n=3 history=12 LRU, 44522 contexts, 1994+2731 n-grams, 503 symbols, 6 blocks, no halting context

| decider | parameters | result | secs |
|---|---|---|---|
| bcps_h | b=1 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=1 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=1 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.002 |
| bcps_h | b=1 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=1 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=1 n=3 hist=12 lru=True | PROVED_NONHALT | 0.144 |
