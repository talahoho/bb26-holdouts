# Stage 2 (deciders): machine 500142

`1RB0LB4RB1RB5RA1LA_2LA0LA3RA2LB0RB---`

**Proved.** Proved non-halting by blockdfa b=2 mnc=2 mod=2 len1=3 len2=1 max_states=40000 max_tuples=60000; certificate re-checked independently: closed: 39303 tuples, 390 automaton states, 320+606 edges, 18 blocks, b=2, 88328 closure checks, no halting tuple

| decider | parameters | result | secs |
|---|---|---|---|
| blockdfa | b=1 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=1 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=1 mnc=2 mod=1 len1=8 len2=0 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.004 |
| blockdfa | b=1 mnc=2 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=2 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=2 len1=8 len2=0 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=1 mnc=3 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=3 mod=2 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=3 mod=2 len1=8 len2=0 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.005 |
| blockdfa | b=1 mnc=2 mod=3 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=3 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=3 len1=8 len2=0 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.005 |
| blockdfa | b=2 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=2 mnc=2 mod=1 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.002 |
| blockdfa | b=2 mnc=2 mod=1 len1=8 len2=0 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.012 |
| blockdfa | b=2 mnc=2 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=2 mnc=2 mod=2 len1=3 len2=1 max_states=40000 max_tuples=60000 | PROVED_NONHALT | 0.032 |
