# Stage 2 (deciders): machine 500019

`1RB0RB3LB2RA0RB3RB_2LA5RA3LA4LB0RB---`

**Proved.** Proved non-halting by blockdfa b=1 mnc=2 mod=2 len1=3 len2=1 max_states=40000 max_tuples=60000; certificate re-checked independently: closed: 13143 tuples, 272 automaton states, 166+316 edges, 6 blocks, b=1, 23254 closure checks, no halting tuple

| decider | parameters | result | secs |
|---|---|---|---|
| blockdfa | b=1 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=1 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=1 mnc=2 mod=1 len1=8 len2=0 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.019 |
| blockdfa | b=1 mnc=2 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=2 len1=3 len2=1 max_states=40000 max_tuples=60000 | PROVED_NONHALT | 0.01 |
