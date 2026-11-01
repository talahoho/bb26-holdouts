# Machine 500003
`1RB3LB5RB4LB1LB2LB_2LA3RA3RA5RA---2LB`

Source: claude/README.md and claude/build.py.

## Observed
Halt is state B reading 4. No halt in 2e10 steps (plain C).
- Left edge enters p = -(2j+1) (state B) at step 4^(2j+1) - 16j + 1 for j >= 1 (j = 0: step 3); p = -(2j+2) one step later.
- Right edge: p = 3i-1 at a_i = 4^(i+1) - d_i, then +5 steps (p = 3i) and +6 steps (p = 3i+1), with d_i = 8t-6 (i = 2t-1) or 8t-3 (i = 2t).
- Laws exact on 67 events; accel.py checks them.
- Tape at left extensions is `0 2^m 1 2`: a self-similar restart, the lead for a proof.

## Strength
Empirical: fitted laws on finite data; the no-halt run proves nothing.

## Not done
- Block rule from the restart, and a proof.
- The original scripts are not stored.
