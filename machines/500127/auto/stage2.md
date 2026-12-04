# Stage 2 (deciders): machine 500127

`1RB1LB4LB5RB1LA0LA_2LA0RA3RB5RB3RA---`

**Proved.** Proved non-halting by n-gram CPS (n=3, history=12 LRU); certificate re-checked independently: closed: 3962 contexts, 426 left and 367 right n-grams, 153 symbols, no halting context

| decider | parameters | result | secs |
|---|---|---|---|
| ngram | n=2 hist=0 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| ngram | n=3 hist=0 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.013 |
| ngram | n=4 hist=0 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.125 |
| ngram | n=2 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| ngram | n=3 hist=1 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.007 |
| ngram | n=2 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.003 |
| ngram | n=2 hist=12 lru=True | HALT_REACHABLE_IN_ABSTRACTION | 0.366 |
| ngram | n=3 hist=2 lru=False | HALT_REACHABLE_IN_ABSTRACTION | 0.015 |
| ngram | n=3 hist=12 lru=True | PROVED_NONHALT | 0.811 |
