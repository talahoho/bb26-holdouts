# Stage 2 (deciders): machine 500445

`1RB3LA4LA---1RA1RB_2LA4LB4RB0LB5RA3RA`

**Proved.** Proved non-halting by blockdfa b=1 mnc=2 mod=2 len1=8 len2=0 max_states=40000 max_tuples=60000; certificate re-checked independently: closed: 18239 tuples, 531 automaton states, 582+134 edges, 6 blocks, b=1, 25596 closure checks, no halting tuple

| decider | parameters | result | secs |
|---|---|---|---|
| blockdfa | b=1 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=1 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=1 mnc=2 mod=1 len1=8 len2=0 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.004 |
| blockdfa | b=1 mnc=2 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=2 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=1 mnc=2 mod=2 len1=8 len2=0 max_states=40000 max_tuples=60000 | PROVED_NONHALT | 0.014 |
