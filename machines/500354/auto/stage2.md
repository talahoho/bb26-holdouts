# Stage 2 (deciders): machine 500354

`1RB3LB5RA---2LA5LA_2LA0RA4RB5RB2LB4LB`

**Proved.** Proved non-halting by blockdfa b=2 mnc=2 mod=1 len1=3 len2=1 max_states=40000 max_tuples=60000; certificate re-checked independently: closed: 23615 tuples, 1364 automaton states, 27+6123 edges, 18 blocks, b=2, 48842 closure checks, no halting tuple

| decider | parameters | result | secs |
|---|---|---|---|
| blockdfa | b=1 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=1 mnc=2 mod=1 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=1 mnc=2 mod=1 len1=8 len2=0 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.029 |
| blockdfa | b=1 mnc=2 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=1 mnc=2 mod=2 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=1 mnc=2 mod=2 len1=8 len2=0 max_states=40000 max_tuples=60000 | LIMIT | 0.076 |
| blockdfa | b=1 mnc=3 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=1 mnc=3 mod=2 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.004 |
| blockdfa | b=1 mnc=3 mod=2 len1=8 len2=0 max_states=40000 max_tuples=60000 | LIMIT | 0.078 |
| blockdfa | b=1 mnc=2 mod=3 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.003 |
| blockdfa | b=1 mnc=2 mod=3 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.002 |
| blockdfa | b=1 mnc=2 mod=3 len1=8 len2=0 max_states=40000 max_tuples=60000 | LIMIT | 0.091 |
| blockdfa | b=2 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=2 mnc=2 mod=1 len1=3 len2=1 max_states=40000 max_tuples=60000 | PROVED_NONHALT | 0.026 |
