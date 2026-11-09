# Stage 2 (deciders): machine 500012

`1RB5RB0RB1LB2RA4RB_0LB2RB3LA4LA1RB---`

**Proved.** Proved non-halting by bcps_h b=1 n=2 hist=12 lru=True; certificate re-checked independently: closed: b=1 n=2 history=12 LRU, 623 contexts, 295+78 n-grams, 181 symbols, 6 blocks, no halting context

| decider | parameters | result | secs |
|---|---|---|---|
| bcps_h | b=1 n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=1 n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| bcps_h | b=1 n=2 hist=12 lru=True | PROVED_NONHALT | 0.002 |
