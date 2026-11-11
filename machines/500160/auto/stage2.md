# Stage 2 (deciders): machine 500160

`1RB3RA4LB2RB1RA---_2LA5LA3LA4RB5LB2RB`

**Proved.** Proved non-halting by bcps_h b=10 n=3 hist=1 lru=False; certificate re-checked independently: closed: b=10 n=3 history=1, 71626 contexts, 20430+4306 n-grams, 383 symbols, 353 blocks, no halting context

| decider | parameters | result | secs |
|---|---|---|---|
| bcps_h | b=6 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.003 |
| bcps_h | b=6 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.019 |
| bcps_h | b=6 n=2 hist=12 lru=True | LIMIT | 1.985 |
| bcps_h | b=6 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=6 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=6 n=3 hist=12 lru=True | LIMIT | 1.735 |
| bcps_h | b=7 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.007 |
| bcps_h | b=7 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.063 |
| bcps_h | b=7 n=2 hist=12 lru=True | LIMIT | 1.152 |
| bcps_h | b=7 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.016 |
| bcps_h | b=7 n=3 hist=2 lru=False | LIMIT | 1.334 |
| bcps_h | b=7 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=8 n=2 hist=1 lru=False | LIMIT | 1.124 |
| bcps_h | b=8 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.049 |
| bcps_h | b=8 n=2 hist=12 lru=True | LIMIT | 1.236 |
| bcps_h | b=8 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.335 |
| bcps_h | b=8 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.092 |
| bcps_h | b=8 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=10 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.665 |
| bcps_h | b=10 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| bcps_h | b=10 n=2 hist=12 lru=True | LIMIT | 1.403 |
| bcps_h | b=10 n=3 hist=1 lru=False | PROVED_NONHALT | 0.197 |
