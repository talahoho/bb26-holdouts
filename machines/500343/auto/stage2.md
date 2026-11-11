# Stage 2 (deciders): machine 500343

`1RB3LB0LB---5LA0RB_2LA5RA4RB4RA5RB2LB`

**Proved.** Proved non-halting by bcps_h b=7 n=3 hist=12 lru=True; certificate re-checked independently: closed: b=7 n=3 history=12 LRU, 108700 contexts, 74493+2223 n-grams, 8537 symbols, 1917 blocks, no halting context

| decider | parameters | result | secs |
|---|---|---|---|
| bcps_h | b=6 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.688 |
| bcps_h | b=6 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.63 |
| bcps_h | b=6 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.771 |
| bcps_h | b=6 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.204 |
| bcps_h | b=6 n=3 hist=2 lru=False | LIMIT | 1.283 |
| bcps_h | b=6 n=3 hist=12 lru=True | LIMIT | 2.125 |
| bcps_h | b=7 n=2 hist=1 lru=False | LIMIT | 0.681 |
| bcps_h | b=7 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.174 |
| bcps_h | b=7 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.319 |
| bcps_h | b=7 n=3 hist=1 lru=False | LIMIT | 1.542 |
| bcps_h | b=7 n=3 hist=2 lru=False | LIMIT | 1.566 |
| bcps_h | b=7 n=3 hist=12 lru=True | PROVED_NONHALT | 0.398 |
