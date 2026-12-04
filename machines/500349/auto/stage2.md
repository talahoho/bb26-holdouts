# Stage 2 (deciders): machine 500349

`1RB2LB4LA0RB2RB4LA_2LA5RB3RA1RB2RA---`

**Proved.** Proved non-halting by blockdfa b=1 mnc=2 mod=2 len1=8 len2=0 max_states=40000 max_tuples=60000; certificate re-checked independently: closed: 3449 tuples, 905 automaton states, 1102+26 edges, 6 blocks, b=1, 4418 closure checks, no halting tuple

| decider | parameters | result | secs |
|---|---|---|---|
| blockdfa | b=1 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=1 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=1 mnc=2 mod=1 len1=8 len2=0 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.007 |
| blockdfa | b=1 mnc=2 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=1 mnc=2 mod=2 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=1 mnc=2 mod=2 len1=8 len2=0 max_states=40000 max_tuples=60000 | PROVED_NONHALT | 0.004 |
