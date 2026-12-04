# Stage 2 (deciders): machine 500053

`1RB2RB3LB4LB5RA---_2LA4RB3LA1RA1LB2LA`

**Proved.** Proved non-halting by bcps_h b=3 n=4 hist=1 lru=False; certificate re-checked independently: closed: b=3 n=4 history=1, 92444 contexts, 1524+1337 n-grams, 113 symbols, 70 blocks, no halting context

| decider | parameters | result | secs |
|---|---|---|---|
| bcps_h | b=9 n=3 hist=12 lru=True | LIMIT | 0.817 |
| bcps_h | b=13 n=3 hist=12 lru=True | LIMIT | 0.648 |
| bcps_h | b=14 n=3 hist=12 lru=True | LIMIT | 0.788 |
| bcps_h | b=3 n=4 hist=1 lru=False | PROVED_NONHALT | 0.187 |
