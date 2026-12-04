# Stage 2 (deciders): machine 500295

`1RB3LA3LA5LA3RA0RB_1LB2RA---4RB3LB0LA`

**Proved.** Proved non-halting by bcps_h b=3 n=3 hist=12 lru=True; certificate re-checked independently: closed: b=3 n=3 history=12 LRU, 8965 contexts, 478+3542 n-grams, 890 symbols, 80 blocks, no halting context

| decider | parameters | result | secs |
|---|---|---|---|
| bcps_h | b=1 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=1 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=1 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.044 |
| bcps_h | b=1 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=1 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=1 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.356 |
| bcps_h | b=2 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=2 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.002 |
| bcps_h | b=2 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.028 |
| bcps_h | b=2 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.009 |
| bcps_h | b=2 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.033 |
| bcps_h | b=2 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.069 |
| bcps_h | b=3 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.014 |
| bcps_h | b=3 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.005 |
| bcps_h | b=3 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.042 |
| bcps_h | b=3 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.003 |
| bcps_h | b=3 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.066 |
| bcps_h | b=3 n=3 hist=12 lru=True | PROVED_NONHALT | 0.028 |
