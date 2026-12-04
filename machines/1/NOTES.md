# Machine 1
`1RB3RB0LB4RA3LA4LA_2LA---4RB3RB5LB5RA`

Source: claude/README.md and claude/build.py (project BB(2,6) investigations). String copied from the project docs, equal in both.

## Status
Profile only. The README summary table says 'Started, abandoned; nothing established'; build.py adds a profile (below). Nothing is proved.

## What was observed
- No halt in 2.6e9 steps of plain C; tape width 3,276 at 2.6e9 (roughly n^0.4, both edges drift outward slowly).
- No halt in 1.0e10 hashlife steps (about 4x time per tape level, 6e6 nodes). That run was not step-validated for this machine.
- Edge-extension gaps are wild (1, 35, 1, 25, 153, 233, 1, 25, 173, 313, 483, 1327, 223, 1241, ...); no monotone law was seen.

## Strength
A run without a halt proves nothing. The numbers above are a profile, not a result.

## Not done
Everything: no rule, no proof, no decider run. The original scripts are not stored.
