# Stage 2 (deciders): machine 500133

`1RB3RA1LA4LA3RB2LA_2LA2LA0LB5LB0RA---`

**Proved.** Proved non-halting by blockdfa b=2 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000; certificate re-checked independently: closed: 28465 tuples, 608 automaton states, 2392+34 edges, 16 blocks, b=2, 57339 closure checks, no halting tuple

| decider | parameters | result | secs |
|---|---|---|---|
| blockdfa | b=1 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=1 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=1 len1=8 len2=0 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=1 mnc=2 mod=2 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.016 |
| blockdfa | b=1 mnc=2 mod=2 len1=8 len2=0 max_states=40000 max_tuples=60000 | LIMIT | 0.064 |
| blockdfa | b=1 mnc=3 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.008 |
| blockdfa | b=1 mnc=3 mod=2 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.026 |
| blockdfa | b=1 mnc=3 mod=2 len1=8 len2=0 max_states=40000 max_tuples=60000 | LIMIT | 0.077 |
| blockdfa | b=1 mnc=2 mod=3 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=1 mnc=2 mod=3 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.002 |
| blockdfa | b=1 mnc=2 mod=3 len1=8 len2=0 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.006 |
| blockdfa | b=2 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000 | PROVED_NONHALT | 0.022 |
