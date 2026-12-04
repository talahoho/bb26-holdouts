# 500234: halts after 1,780,607,461,378 steps

Status **Halts** (stage 2q, 2026-11-15). String: `1RB2RB4RB1LA---3LB_2LA2LB3RB5RB5RB0RB`

Halts after exactly 1,780,607,461,378 steps (state A reading 4, head -18, span -24..1,089,525). Found by hl2 (stage 2q) in a 15 s run: level 12, start offset 40000, 5.6 s, 22M nodes; five further configurations (levels 11 to 14, offsets 30000/40000/60001) give the same count. tools/jitck.py (plain C, six checkpointed slices, about 40 minutes) agrees. Wide growing tape (about 1.1 million cells); Cascade reached only 4e9 steps in 20 s. Stage 2p's acck reached 10^11.55.

## Facts
* [theorem] Halts after exactly 1,780,607,461,378 steps (state A reading 4, head -18, span -24..1,089,525). Support: tools/jitck.py plain C (6 slices of 3.4e11) agrees; hl2 in 5 (level, offset) configurations agrees.

## Reproduce
* `python3 tools/jitck.py 1RB2RB4RB1LA---3LB_2LA2LB3RB5RB5RB0RB /tmp/ck234.bin 3.4e11   # repeat until HALT (6 runs)`: plain C halts at the same step (HALT 1780607461378 state A sym 4 head -18 span -24 1089525) (verified: ran 2026-11-15)
* `g++ -O2 -o hl2 tools/hl2.cpp && ./hl2 1RB2RB4RB1LA---3LB_2LA2LB3RB5RB5RB0RB 30 25 0 0 40000 12`: hashlife reports status=1 steps=1780607461378 (verified: ran 2026-11-15)

## Open
No Lean model, no closed form for the halting time. Not found by the 0.5 s and 2 s screens; only the 15 s run reached the halt (5.6 s of work).

See `docs/STAGE_2Q_PROGRESS.md` (project: `claude/STAGE_2Q_PROGRESS.md`) and `docs/CASCADE.md`.
