# Machine 500001
`1RB1LB3RA2RA5RA4LA_1LA2RA2LB4LA---3LA`

Source: claude/README.md and claude/build.py.

## Observed
- No halt in 3e10 steps (plain C). Halt would be state B reading 4.
- Left edge reaches -(2j+1) at step 3^(2j+1) - 2j(2j+1); exact for j = 0..10 (ext.c logs left-extension times).
- Extension times grow like powers of 3 with a quadratic correction.

## Strength
A fitted law checked on 11 events (Empirical). The no-halt run proves nothing.

## Not done
- No block rule, no tape-level description, no proof attempted beyond the law.
- A Hanoi-type block lemma is expected but not found.
- The original scripts are not stored.
