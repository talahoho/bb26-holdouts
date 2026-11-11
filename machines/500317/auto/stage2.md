# Stage 2 (deciders): machine 500317

`1RB3LA0RB1RA1LA3RA_2LA5LB0RA4LB---2RA`

**Proved.** Proved non-halting by bcps_h b=12 n=3 hist=1 lru=False; certificate re-checked independently: closed: b=12 n=3 history=1, 50258 contexts, 1112+2122 n-grams, 1085 symbols, 914 blocks, no halting context

| decider | parameters | result | secs |
|---|---|---|---|
| bcps_h | b=6 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.024 |
| bcps_h | b=6 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.019 |
| bcps_h | b=6 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.045 |
| bcps_h | b=6 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.013 |
| bcps_h | b=6 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.128 |
| bcps_h | b=6 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.29 |
| bcps_h | b=7 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.068 |
| bcps_h | b=7 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.043 |
| bcps_h | b=7 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.02 |
| bcps_h | b=7 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.233 |
| bcps_h | b=7 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.271 |
| bcps_h | b=7 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.045 |
| bcps_h | b=8 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.067 |
| bcps_h | b=8 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.011 |
| bcps_h | b=8 n=2 hist=12 lru=True | LIMIT | 2.783 |
| bcps_h | b=8 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.46 |
| bcps_h | b=8 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.022 |
| bcps_h | b=8 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.46 |
| bcps_h | b=10 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.003 |
| bcps_h | b=10 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.004 |
| bcps_h | b=10 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.002 |
| bcps_h | b=10 n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.039 |
| bcps_h | b=10 n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.459 |
| bcps_h | b=10 n=3 hist=12 lru=True | LIMIT | 1.478 |
| bcps_h | b=12 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.066 |
| bcps_h | b=12 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.151 |
| bcps_h | b=12 n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.009 |
| bcps_h | b=12 n=3 hist=1 lru=False | PROVED_NONHALT | 0.112 |
