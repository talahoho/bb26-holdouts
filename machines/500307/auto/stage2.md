# Stage 2 (deciders): machine 500307

`1RB5RA---1LA5RB4LA_2LB3LA4LA1RB0RA2LB`

**Proved.** Proved non-halting by blockdfa b=2 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000; certificate re-checked independently: closed: 9690 tuples, 607 automaton states, 2392+28 edges, 18 blocks, b=2, 19585 closure checks, no halting tuple

| decider | parameters | result | secs |
|---|---|---|---|
| blockdfa | b=1 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=1 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=1 len1=8 len2=0 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.002 |
| blockdfa | b=1 mnc=2 mod=2 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.004 |
| blockdfa | b=1 mnc=2 mod=2 len1=8 len2=0 max_states=40000 max_tuples=60000 | LIMIT | 0.07 |
| blockdfa | b=1 mnc=3 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.003 |
| blockdfa | b=1 mnc=3 mod=2 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.006 |
| blockdfa | b=1 mnc=3 mod=2 len1=8 len2=0 max_states=40000 max_tuples=60000 | LIMIT | 0.084 |
| blockdfa | b=1 mnc=2 mod=3 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=3 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=3 len1=8 len2=0 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=2 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000 | PROVED_NONHALT | 0.01 |
