# Stage 2 (deciders): machine 500340

`1RB2LA5RB4LA1RB---_1LA3RB3LB1LB1RA3RB`

**Proved.** Proved non-halting by blockdfa b=1 mnc=2 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000; certificate re-checked independently: closed: 2722 tuples, 128 automaton states, 37+181 edges, 6 blocks, b=1, 4294 closure checks, no halting tuple

| decider | parameters | result | secs |
|---|---|---|---|
| blockdfa | b=1 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=1 mnc=2 mod=1 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.002 |
| blockdfa | b=1 mnc=2 mod=1 len1=8 len2=0 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.004 |
| blockdfa | b=1 mnc=2 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | PROVED_NONHALT | 0.002 |
