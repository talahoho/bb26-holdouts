# Stage 2 (deciders): machine 500360

`1RB5RB1LB0LA3RB0LA_2LB3RA3RB4LA4RB---`

**Proved.** Proved non-halting by blockdfa b=2 mnc=2 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000; certificate re-checked independently: closed: 1507 tuples, 72 automaton states, 76+49 edges, 9 blocks, b=2, 2505 closure checks, no halting tuple

| decider | parameters | result | secs |
|---|---|---|---|
| blockdfa | b=1 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=1 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.002 |
| blockdfa | b=1 mnc=2 mod=1 len1=8 len2=0 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.004 |
| blockdfa | b=1 mnc=2 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=2 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=1 mnc=2 mod=2 len1=8 len2=0 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.008 |
| blockdfa | b=1 mnc=3 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=3 mod=2 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=1 mnc=3 mod=2 len1=8 len2=0 max_states=40000 max_tuples=60000 | LIMIT | 0.045 |
| blockdfa | b=1 mnc=2 mod=3 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=3 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.004 |
| blockdfa | b=1 mnc=2 mod=3 len1=8 len2=0 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.011 |
| blockdfa | b=2 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=2 mnc=2 mod=1 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.009 |
| blockdfa | b=2 mnc=2 mod=1 len1=8 len2=0 max_states=40000 max_tuples=60000 | LIMIT | 0.045 |
| blockdfa | b=2 mnc=2 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | PROVED_NONHALT | 0.001 |
