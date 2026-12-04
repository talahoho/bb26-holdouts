# Stage 2 (deciders): machine 500415

`1RB3RA4LA2LA2RA1LB_2LA0RB5LA2RB4RB---`

**Proved.** Proved non-halting by blockdfa b=1 mnc=2 mod=2 len1=3 len2=1 max_states=40000 max_tuples=60000; certificate re-checked independently: closed: 9321 tuples, 790 automaton states, 1758+26 edges, 6 blocks, b=1, 14921 closure checks, no halting tuple

| decider | parameters | result | secs |
|---|---|---|---|
| blockdfa | b=1 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=1 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=1 len1=8 len2=0 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=2 len1=3 len2=1 max_states=40000 max_tuples=60000 | PROVED_NONHALT | 0.009 |
