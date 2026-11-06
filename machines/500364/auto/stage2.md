# Stage 2 (deciders): machine 500364

`1RB2RA3RB4LA5LB---_2LA3RA4RB4LA1LB0LB`

**Proved.** Proved non-halting by blockdfa b=1 mnc=2 mod=2 len1=3 len2=1 max_states=40000 max_tuples=60000; certificate re-checked independently: closed: 4007 tuples, 153 automaton states, 106+175 edges, 6 blocks, b=1, 7273 closure checks, no halting tuple

| decider | parameters | result | secs |
|---|---|---|---|
| blockdfa | b=1 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=1 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=1 len1=8 len2=0 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=2 len1=3 len2=1 max_states=40000 max_tuples=60000 | PROVED_NONHALT | 0.003 |
