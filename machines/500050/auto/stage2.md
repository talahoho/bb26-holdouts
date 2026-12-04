# Stage 2 (deciders): machine 500050

`1RB---4RA4LA5RB0LA_2LB2RB3LA4RB3RB---`

**Proved.** Proved non-halting by blockdfa b=1 mnc=2 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000; certificate re-checked independently: closed: 4601 tuples, 106 automaton states, 130+83 edges, 6 blocks, b=1, 9579 closure checks, no halting tuple

| decider | parameters | result | secs |
|---|---|---|---|
| blockdfa | b=1 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=1 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=1 mnc=2 mod=1 len1=8 len2=0 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.007 |
| blockdfa | b=1 mnc=2 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | PROVED_NONHALT | 0.004 |
