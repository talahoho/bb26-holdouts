# Handoff after stage 2q (2026-11-15): supersedes the status lines of HANDOFF_REMAINING_DECIDERS.md

State: **124 Proved, 15 Halts, 362 unknown** of 501. Halters: 500013, 500026, 500033, 500109, 500175, 500179, 500187, 500193, 500324, 500352, 500451 (before) and **500234, 500308, 500342, 500362** (stage 2q). Plain-C confirmed: the stage 2p six, 500308, 500362, 500234. Engine-only: 500175, 500187, 500451, and 500342 (two algorithm families: hashlife `hl2`, Cascade `casc`). Details: `STAGE_2Q_PROGRESS.md`, `CASCADE_VS_HASHLIFE.md`. Registry 153 records, 0 errors; fast engine tests `tests/engines3_test.py`.

## New tools (project: claude/tools/, repo: tools/)
`hl2.cpp` (unbounded hashlife, GC, lower-bound reporting; `hl2 CODE secs [maxn_log2] [dump] [trace] [offset/65536] [level0]`), `casc.cpp` (Cascade; `casc CODE kL kR secs [stopat] [dump] [hashbits]`, windows up to 63 cells), `jitck.py` (checkpointed plain C: repeat the same command until HALT), drivers `hunt3.py`, `deep3.py`, `h2h3.py`, `parstudy3.py`, `feat3.py`, test `tests/engines3_test.py`. Build: `g++ -O2 -o hl2 tools/hl2.cpp`. Background jobs die when a turn ends: slice anything over about 9 minutes.

## Lessons to keep
* Run a **portfolio** of (level, offset) configurations: reach differs by 2 to 9 orders on the same machine, and the four halters were found by four different screens (0.5 s, 2 s, 15 s, random-sample run).
* The 0.5 s screen is too short; 2 s to 15 s finds more. Every halter found needed 0.4 to 5.6 s of work.
* Big reach is not nearness to a halt: 500469, 500258, 500170 (level cap 2^62 cells, 10^20.8 to 10^21.3) are fast self-similar expanders.
* Cascade with a window of 40 cells ties hashlife on narrow tapes (500308: 0.4 s) and is far behind on wide ones.

## Open, in priority order
0. **Halt hunting.** (a) Portfolio at 5 to 30 s on all 362 machines (about 2 h); (b) Cascade k = 17..23 on machines with tape < 100 cells at 1e9 steps; (c) lift hashlife's level cap (u128 positions); (d) plain-C confirm 500342 (`jitck.py`, 8 slices of 3.4e11); (e) hashlife with Cascade leaves; adaptive window radius.
1. **Rule extraction** as before (longitudinal fits -> `ruleset` lemmas); new candidates: the three expanders (width about steps^0.88) and the 500308 counter (Lean model).
2. to 11.: unchanged from `HANDOFF_REMAINING_DECIDERS.md` (ruleset for exponential counters, phase-aligned closure deciders, FAR follow-ups, D5-D7, Lean checker, simulator ideas now partly done: hashlife unbounded and Cascade built; JIT exists as `jitk.py` / `jitck.py`).

## Open machines
362 unknown. Named hard: 500005, 500011 (conditional Lean), 500016, 500022 (irregular; no engine gets past 10^9.3 on 500016/500022).
