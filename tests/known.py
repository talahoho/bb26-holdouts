"""Machines with independently recorded behaviour (from the earlier project notes), used as regression data.
The strings for ids 500000..500023 are a second, independent copy of list lines 1..24."""

KNOWN_STRINGS = {
    500000: '1RB4RA4RB4RB3LA2LA_2LB3LA5LA0RA2LB---',
    500001: '1RB1LB3RA2RA5RA4LA_1LA2RA2LB4LA---3LA',
    500002: '1RB---2LB3LB3RB0LA_2LB3RA5RB4LA4RB2LA',
    500003: '1RB3LB5RB4LB1LB2LB_2LA3RA3RA5RA---2LB',
    500004: '1RB3LA4LA5RA1RB4LB_2LA3RA---1RA1RB0LA',
    500005: '1RB4RB5RB0LB1RA---_2LB1RB3RB2LA3RB3RB',
    500006: '1RB3LB5LA5LB2RA3RA_2LA2LB4RB1RA0LB---',
    500007: '1RB1LA3RB4RB5LB2LA_2LA0RA3LA1LB---3RA',
    500008: '1RB3LA1LA---2RB2LA_2LA5LA4LB4RA3LB0LA',
    500009: '1RB3RA4LB1LA5LB0RA_2LA5LA---5LA3RB1RB',
    500010: '1RB3LB---4RB5RA4LA_2LA5LA1RA4LB1RB3RB',
    500011: '1RB0RA3LB0LA---5RB_2LA5RB1RB4LB3RB4LA',
    500012: '1RB5RB0RB1LB2RA4RB_0LB2RB3LA4LA1RB---',
    500013: '1RB4RB5RB4LB3RA0LA_2LB3LA---4LA0RA3LB',
    500014: '1RB3RB---0LB5LA5RA_2LA4LB4LA5RA1RB4RB',
    500015: '1RB3LA5RA1RA5RB2LA_2LB1LA4LA3RB---2RA',
    500016: '1RB3RA4LB---1LB2LB_2LA2RB5RB4RB3LA1LA',
    500017: '1RB3LB2RA4RA3LA3LB_2LA3RA3RB2LB5LA---',
    500018: '1RB2LA---4RB3RA4LB_1LB1RA3LB4LA5RB3LB',
    500019: '1RB0RB3LB2RA0RB3RB_2LA5RA3LA4LB0RB---',
    500020: '1RB3RB------3RB0LB_2LA5RB1LB4RB5LA1LA',
    500021: '1RB2LA5RB4RA1LA0RA_2LB2LA3RB4LB1LA---',
    500022: '1RB3RA1LB1RB5RA---_2LA4RA0LB2LB0RB1LA',
    500023: '1RB3LA4LA0RB5LA2RA_2LA---0LB1RA4RB3LA',
}

# Recorded edge-extension times (step at which the edge first reached distance m), exact in the notes.
R500012 = [1, 18, 141, 910, 5465, 32106, 187493, 1093286, 6372785, 37144130, 216492861, 1261814078]
L500012 = [5, 80, 541, 3288, 19381, 113280, 660685, 3851336, 22447973, 130837296, 762576765]


# List machines proved non-halting by the stage 2 deciders added in stage 2b (RepWL / block CPS / FAR; 500010 by the literature-form RepWL, stage 2e), with the rung parameters
# of one cheap proving configuration each (tests/stage2b.py re-runs them and re-checks the certificates).
DECIDED_BY = {
    500228: ('far', dict(d=2, shared=False, det=False, conflicts=20000)),
    500395: ('far', dict(d=2, shared=False, det=False, conflicts=20000)),
    500001: ('far', dict(d=3, shared=False, det=False, conflicts=20000)),
    500038: ('far', dict(d=3, shared=False, det=False, conflicts=20000)),
    500084: ('far', dict(d=3, shared=False, det=False, conflicts=20000)),
    500443: ('far', dict(d=3, shared=False, det=False, conflicts=20000)),
    500000: ('far', dict(d=4, shared=False, det=False, conflicts=20000)),
    500010: ('repwl3', dict(b=111, T=2, secs=60, max_configs=60000, max_half=200)),
    500281: ('block_cps', dict(b=4, n=3, secs=20, max_ctx=100000)),
}
