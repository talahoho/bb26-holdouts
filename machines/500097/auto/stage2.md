# Stage 2 (deciders): machine 500097

`1RB3RA4LA1LA3RB0LA_2LA4RB5RA---5LB3RA`

**Proved.** Proved non-halting by blockdfa b=1 mnc=2 mod=1 len1=3 len2=1 max_states=40000 max_tuples=60000; certificate re-checked independently: closed: 23341 tuples, 258 automaton states, 345+170 edges, 6 blocks, b=1, 44718 closure checks, no halting tuple

| decider | parameters | result | secs |
|---|---|---|---|
| blockdfa | b=1 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=1 mnc=2 mod=1 len1=3 len2=1 max_states=40000 max_tuples=60000 | PROVED_NONHALT | 0.017 |
