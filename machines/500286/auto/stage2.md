# Stage 2 (deciders): machine 500286

`1RB2RB4LB3LB0LA---_1LA3RB0LB0RA5RA2RA`

**Proved.** Proved non-halting by bcps_h b=14 n=3 hist=12 lru=True; certificate re-checked independently: closed: b=14 n=3 history=12 LRU, 91723 contexts, 37118+43624 n-grams, 72469 symbols, 40175 blocks, no halting context

| decider | parameters | result | secs |
|---|---|---|---|
| bcps_h | b=9 n=3 hist=12 lru=True | LIMIT | 3.15 |
| bcps_h | b=13 n=3 hist=12 lru=True | LIMIT | 5.07 |
| bcps_h | b=14 n=3 hist=12 lru=True | PROVED_NONHALT | 0.781 |
