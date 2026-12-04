# 500308: halts after 137,438,988,332 steps

Status **Halts** (stage 2q, 2026-11-15). String: `1RB1RB2RB4RA3LA5LA_2LB3RB4LA5RB---4RA`

Halts after exactly 137,438,988,332 steps (= 2^37 + 34,860; state B reading 4, head 52, span -1..53). Found by the unbounded hashlife engine hl2 (stage 2q, 0.5 s, three start configurations agree); tools/jitk.py (plain C, 3 min 44 s) and the Cascade engine casc (windows k=8 and k=10) give the same count. The tape stays 37 cells wide from step 1e5 to about 1.3e11: a width-33 register of 3/5 digits behaves like a binary counter.

## Facts
* [theorem] Halts after exactly 137,438,988,332 steps (state B reading 4, head 52, span -1..53). Support: tools/jitk.py (plain C, 3m44s) agrees; hl2 (l10/p60001, l12/p40000, l12/p60001) and casc k=8,8 and k=10,10 give the same count.
* [observation] Tape width is 37 cells at steps 1e5, 1e7, 1e9, 1e10, 5e10 and 1.3e11 (casc stopat dumps, k=8); it widens to 46 cells only in the last phase before the halt. Support: 7 exact dumps compared on this machine only; not a law.
* [observation] At the checkpoints (state A, head next to the left marker) the register of 3/5 digits read as binary (5=0, 3=1, last cell most significant) increases by exactly 1 for the first 40 checkpoints and jumps only when a digit is appended; the register is 33 digits long from checkpoint 4162 (step about 1e5) to the end of the sampled 4e5 steps. Support: python simulation of the first 4e5 steps (24,974 checkpoints); NOT checked beyond that.

## Reproduce
* `python3 tools/jitk.py 1RB1RB2RB4RA3LA5LA_2LB3RB4LA5RB---4RA 2e11`: plain C halts at the same step (HALT 137438988332 state B sym 4 head 52 span -1 53) (verified: ran 2026-11-15)
* `g++ -O2 -o hl2 tools/hl2.cpp && ./hl2 1RB1RB2RB4RA3LA5LA_2LB3RB4LA5RB---4RA 20 25 0 0 40000 12`: hashlife reports status=1 steps=137438988332 (verified: ran 2026-11-15)
* `g++ -O2 -o casc tools/casc.cpp && ./casc 1RB1RB2RB4RA3LA5LA_2LB3RB4LA5RB---4RA 10 10 150`: Cascade windows k=10 report status=1 steps=137438988332 (verified: ran 2026-11-15)

## Open
No Lean model and no proof of the counter law; the halting time 2^37+34,860 is observed, not derived. The earlier engines (acck, stage 2p, 3 s) reached only 10^9.8 steps on this machine.

See `docs/STAGE_2Q_PROGRESS.md` (project: `claude/STAGE_2Q_PROGRESS.md`) and `docs/CASCADE.md`.
