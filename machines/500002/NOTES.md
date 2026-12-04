# Machine 500002
`1RB---2LB3LB3RB0LA_2LB3RA5RB4LA4RB2LA`

Source: claude/README.md and claude/build.py.

## Observed
Halt is state A reading 1. Edge-extension times satisfy a Fibonacci-type recurrence.
- Left: a_i = a_(i-1) + a_(i-2) + 3i + 11 - (-1)^i with a_0 = 5, a_1 = 20; exact on 39 left observations.
- Right: the same Fibonacci form with constant 12 or 13 by parity; exact on 41 right observations.
- accel.py reproduces the law and gives the exact time of extension #5000 (1,047 digits); that is an extrapolation by the recurrence, not a simulation.
- acc.py, a run-length accelerator, gained only about 1.3x.

## Strength
Empirical: a fitted law checked on finite data. No step bound for a plain run is stated in the sources.

## Not done
- Why a Fibonacci recurrence arises; no tape-level rule; no proof.
- The original scripts are not stored.
