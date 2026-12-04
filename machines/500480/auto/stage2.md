# Stage 2 (deciders): machine 500480

`1RB3RB5RB1LB2LA2LA_2LA3LA4RB1RA0RB---`

**Proved.** Proved non-halting by bcps_h b=13 n=3 hist=12 lru=True; certificate re-checked independently: closed: b=13 n=3 history=12 LRU, 6345 contexts, 564+268 n-grams, 280 symbols, 200 blocks, no halting context

| decider | parameters | result | secs |
|---|---|---|---|
| bcps_h | b=9 n=3 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.003 |
| bcps_h | b=13 n=3 hist=12 lru=True | PROVED_NONHALT | 0.013 |
