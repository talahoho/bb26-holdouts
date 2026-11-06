# Stage 2 (deciders): machine 500275

`1RB2LA5RB4RA3LA4LA_0LA3RA0LB0RB2RB---`

**Proved.** Proved non-halting by blockdfa b=1 mnc=2 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000; certificate re-checked independently: closed: 8982 tuples, 439 automaton states, 897+56 edges, 6 blocks, b=1, 13881 closure checks, no halting tuple

| decider | parameters | result | secs |
|---|---|---|---|
| blockdfa | b=1 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=1 mnc=2 mod=1 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=1 mnc=2 mod=1 len1=8 len2=0 max_states=40000 max_tuples=60000 | LIMIT | 0.063 |
| blockdfa | b=1 mnc=2 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | PROVED_NONHALT | 0.007 |
