# Stage 2 (deciders): machine 500241

`1RB3LB0RA5LA2LB0RB_2LA5LA4LB---5RA5RA`

**Proved.** Proved non-halting by bcps_h b=10 n=3 hist=12 lru=True; certificate re-checked independently: closed: b=10 n=3 history=12 LRU, 26287 contexts, 9010+1139 n-grams, 2571 symbols, 905 blocks, no halting context

| decider | parameters | result | secs |
|---|---|---|---|
| bcps_h | b=6 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.149 |
| bcps_h | b=6 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 1.545 |
| bcps_h | b=6 n=2 hist=12 lru=True | LIMIT | 1.391 |
| bcps_h | b=6 n=3 hist=1 lru=False | LIMIT | 1.095 |
| bcps_h | b=6 n=3 hist=2 lru=False | LIMIT | 0.896 |
| bcps_h | b=6 n=3 hist=12 lru=True | LIMIT | 1.109 |
| bcps_h | b=7 n=2 hist=1 lru=False | LIMIT | 3.482 |
| bcps_h | b=7 n=2 hist=2 lru=False | LIMIT | 2.495 |
| bcps_h | b=7 n=2 hist=12 lru=True | LIMIT | 1.06 |
| bcps_h | b=7 n=3 hist=1 lru=False | LIMIT | 0.745 |
| bcps_h | b=7 n=3 hist=2 lru=False | LIMIT | 0.888 |
| bcps_h | b=7 n=3 hist=12 lru=True | LIMIT | 1.103 |
| bcps_h | b=8 n=2 hist=1 lru=False | LIMIT | 2.058 |
| bcps_h | b=8 n=2 hist=2 lru=False | LIMIT | 1.697 |
| bcps_h | b=8 n=2 hist=12 lru=True | LIMIT | 1.086 |
| bcps_h | b=8 n=3 hist=1 lru=False | LIMIT | 0.866 |
| bcps_h | b=8 n=3 hist=2 lru=False | LIMIT | 0.889 |
| bcps_h | b=8 n=3 hist=12 lru=True | LIMIT | 1.343 |
| bcps_h | b=10 n=2 hist=1 lru=False | LIMIT | 1.154 |
| bcps_h | b=10 n=2 hist=2 lru=False | LIMIT | 1.418 |
| bcps_h | b=10 n=2 hist=12 lru=True | LIMIT | 0.907 |
| bcps_h | b=10 n=3 hist=1 lru=False | LIMIT | 1.067 |
| bcps_h | b=10 n=3 hist=2 lru=False | LIMIT | 1.378 |
| bcps_h | b=10 n=3 hist=12 lru=True | PROVED_NONHALT | 0.096 |
