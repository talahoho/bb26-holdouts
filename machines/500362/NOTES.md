# 500362: halts after 962,389,045,738 steps

Status **Halts** (stage 2q, 2026-11-15). String: `1RB3LA1RB0RA1LA0RB_2LA4RA4LA2LB5LA---`

Halts after exactly 962,389,045,738 steps (state B reading 5, head 24, span -1,201,486..24). Found by hl2 (stage 2q): level 12, start offset 40000, 2.1 s, 5.2M nodes; 13 of 15 configurations of the sweep halt at the same count. tools/jitck.py (plain C, three checkpointed slices, about 20 minutes) agrees. The tape grows to 1.2 million cells to the left, so Cascade (fixed windows) is the wrong engine: 6.9e9 steps in 30 s. Stage 2p's acck reached 10^11.87 steps, 23% short.

## Facts
* [theorem] Halts after exactly 962,389,045,738 steps (state B reading 5, head 24, span -1,201,486..24). Support: tools/jitck.py plain C (3 slices of 3.4e11) agrees; hl2 13 of 15 configurations agree.

## Reproduce
* `python3 tools/jitck.py 1RB3LA1RB0RA1LA0RB_2LA4RA4LA2LB5LA--- /tmp/ck362.bin 3.4e11   # repeat until HALT (3 runs)`: plain C halts at the same step (HALT 962389045738 state B sym 5 head 24 span -1201486 24) (verified: ran 2026-11-15)
* `g++ -O2 -o hl2 tools/hl2.cpp && ./hl2 1RB3LA1RB0RA1LA0RB_2LA4RA4LA2LB5LA--- 20 25 0 0 40000 12`: hashlife reports status=1 steps=962389045738 (verified: ran 2026-11-15)

## Open
No Lean model, no closed form for the halting time.

See `docs/STAGE_2Q_PROGRESS.md` (project: `claude/STAGE_2Q_PROGRESS.md`) and `docs/CASCADE.md`.
