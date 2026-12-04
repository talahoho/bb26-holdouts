# Stage 2 (deciders): machine 500239

`1RB3RA4RB1LA3LB1LB_2LA0RA0RB1LB5LA---`

**Proved.** Proved non-halting by blockdfa b=1 mnc=2 mod=1 len1=8 len2=0 max_states=40000 max_tuples=60000; certificate re-checked independently: closed: 19823 tuples, 499 automaton states, 609+128 edges, 6 blocks, b=1, 30118 closure checks, no halting tuple

| decider | parameters | result | secs |
|---|---|---|---|
| blockdfa | b=1 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=1 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=1 len1=8 len2=0 max_states=40000 max_tuples=60000 | PROVED_NONHALT | 0.015 |
