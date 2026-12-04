# Stage 2 (deciders): machine 500376

`1RB3RB4RB4LA0RB1LA_0LB2LA3RA---5LA1RA`

**Proved.** Proved non-halting by bcps_h b=10 n=3 hist=12 lru=True; certificate re-checked independently: closed: b=10 n=3 history=12 LRU, 135339 contexts, 11542+42268 n-grams, 25705 symbols, 13279 blocks, no halting context

| decider | parameters | result | secs |
|---|---|---|---|
| bcps_h | b=6 n=2 hist=1 lru=False | LIMIT | 1.305 |
| bcps_h | b=6 n=2 hist=2 lru=False | LIMIT | 0.974 |
| bcps_h | b=6 n=2 hist=12 lru=True | LIMIT | 1.056 |
| bcps_h | b=6 n=3 hist=1 lru=False | LIMIT | 1.391 |
| bcps_h | b=6 n=3 hist=2 lru=False | LIMIT | 1.796 |
| bcps_h | b=6 n=3 hist=12 lru=True | LIMIT | 2.083 |
| bcps_h | b=7 n=2 hist=1 lru=False | LIMIT | 0.787 |
| bcps_h | b=7 n=2 hist=2 lru=False | LIMIT | 0.88 |
| bcps_h | b=7 n=2 hist=12 lru=True | LIMIT | 1.042 |
| bcps_h | b=7 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.48 |
| bcps_h | b=7 n=3 hist=2 lru=False | LIMIT | 2.022 |
| bcps_h | b=7 n=3 hist=12 lru=True | LIMIT | 2.592 |
| bcps_h | b=8 n=2 hist=1 lru=False | LIMIT | 0.867 |
| bcps_h | b=8 n=2 hist=2 lru=False | LIMIT | 0.944 |
| bcps_h | b=8 n=2 hist=12 lru=True | LIMIT | 1.308 |
| bcps_h | b=8 n=3 hist=1 lru=False | LIMIT | 1.513 |
| bcps_h | b=8 n=3 hist=2 lru=False | LIMIT | 1.743 |
| bcps_h | b=8 n=3 hist=12 lru=True | LIMIT | 2.681 |
| bcps_h | b=10 n=2 hist=1 lru=False | LIMIT | 1.229 |
| bcps_h | b=10 n=2 hist=2 lru=False | LIMIT | 1.115 |
| bcps_h | b=10 n=2 hist=12 lru=True | LIMIT | 2.256 |
| bcps_h | b=10 n=3 hist=1 lru=False | LIMIT | 2.342 |
| bcps_h | b=10 n=3 hist=2 lru=False | LIMIT | 2.825 |
| bcps_h | b=10 n=3 hist=12 lru=True | PROVED_NONHALT | 0.808 |
