# 500342: halts after 2,791,790,408,479 steps

Status **Halts** (stage 2q, 2026-11-15). String: `1RB3LA---3RA4RB5LB_2LA1RA1RA4LB5RB3LB`

Halts after exactly 2,791,790,408,479 steps. Found by the unbounded hashlife engine hl2 (stage 2q): level 12, start offset 40000, 0.96 s, 174,351 nodes; 6 of 15 (level, offset) configurations of the parameter sweep halt at the same count. The Cascade engine casc (window k=11, 570 s, 2.7e9 windows, tape 37 cells at the halt) reproduces the count: two independent algorithm families agree. NOT plain-C confirmed (about 66 minutes with tools/jitck.py).

## Facts
* [theorem] Halts after exactly 2,791,790,408,479 steps. Support: hl2 (6 configurations) and casc k=11,11 agree; the older engine acck reached only 10^11.1 in 60 s and its hashlife node table filled; plain C not run.
* [observation] Tape width is 34 cells at 1.3e11 steps and 37 cells at the halt (casc). Support: casc runs of 30 s and 570 s.

## Reproduce
* `g++ -O2 -o hl2 tools/hl2.cpp && ./hl2 1RB3LA---3RA4RB5LB_2LA1RA1RA4LB5RB3LB 20 25 0 0 40000 12`: hashlife reports status=1 steps=2791790408479 (verified: ran 2026-11-15)
* `g++ -O2 -o casc tools/casc.cpp && ./casc 1RB3LA---3RA4RB5LB_2LA1RA1RA4LB5RB3LB 11 11 700 0 0 25`: Cascade reports status=1 steps=2791790408479 (the 570 s run ended at the halt; allow more time on a slower machine) (verified: ran 2026-11-15)
* `python3 tools/jitck.py 1RB3LA---3RA4RB5LB_2LA1RA1RA4LB5RB3LB /tmp/ck342.bin 3.4e11   # repeat 8 times`: plain C, checkpointed slices of about 7 minutes; prints HALT n when done (verified: not run)

## Open
Plain-C confirmation not done. No Lean model, no closed form for the halting time.

See `docs/STAGE_2Q_PROGRESS.md` (project: `claude/STAGE_2Q_PROGRESS.md`) and `docs/CASCADE.md`.
