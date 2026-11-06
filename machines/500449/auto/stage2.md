# Stage 2 (deciders): machine 500449

`1RB3RB0RB---2LB4RA_2LA5RB4RB3RB5LB0RA`

**Proved.** Proved non-halting by blockdfa b=4 mnc=2 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000; certificate re-checked independently: closed: 27181 tuples, 513 automaton states, 618+270 edges, 26 blocks, b=4, 46872 closure checks, no halting tuple

| decider | parameters | result | secs |
|---|---|---|---|
| blockdfa | b=1 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=1 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=1 len1=8 len2=0 max_states=40000 max_tuples=60000 | LIMIT | 0.05 |
| blockdfa | b=1 mnc=2 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=1 mnc=2 mod=2 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=2 mod=2 len1=8 len2=0 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=1 mnc=3 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=3 mod=2 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.0 |
| blockdfa | b=1 mnc=3 mod=2 len1=8 len2=0 max_states=40000 max_tuples=60000 | LIMIT | 0.059 |
| blockdfa | b=1 mnc=2 mod=3 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.003 |
| blockdfa | b=1 mnc=2 mod=3 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.004 |
| blockdfa | b=1 mnc=2 mod=3 len1=8 len2=0 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=2 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.017 |
| blockdfa | b=2 mnc=2 mod=1 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.003 |
| blockdfa | b=2 mnc=2 mod=1 len1=8 len2=0 max_states=40000 max_tuples=60000 | LIMIT | 0.039 |
| blockdfa | b=2 mnc=2 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=2 mnc=2 mod=2 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.002 |
| blockdfa | b=2 mnc=2 mod=2 len1=8 len2=0 max_states=40000 max_tuples=60000 | LIMIT | 0.049 |
| blockdfa | b=2 mnc=3 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.001 |
| blockdfa | b=2 mnc=3 mod=2 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.044 |
| blockdfa | b=2 mnc=3 mod=2 len1=8 len2=0 max_states=40000 max_tuples=60000 | LIMIT | 0.057 |
| blockdfa | b=2 mnc=2 mod=3 len1=2 len2=1 max_states=40000 max_tuples=60000 | LIMIT | 0.048 |
| blockdfa | b=2 mnc=2 mod=3 len1=3 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.006 |
| blockdfa | b=2 mnc=2 mod=3 len1=8 len2=0 max_states=40000 max_tuples=60000 | LIMIT | 0.07 |
| blockdfa | b=4 mnc=2 mod=1 len1=2 len2=1 max_states=40000 max_tuples=60000 | HALT_REACHABLE_IN_ABSTRACTION | 0.004 |
| blockdfa | b=4 mnc=2 mod=1 len1=3 len2=1 max_states=40000 max_tuples=60000 | LIMIT | 0.042 |
| blockdfa | b=4 mnc=2 mod=1 len1=8 len2=0 max_states=40000 max_tuples=60000 | LIMIT | 0.05 |
| blockdfa | b=4 mnc=2 mod=2 len1=2 len2=1 max_states=40000 max_tuples=60000 | PROVED_NONHALT | 0.022 |
