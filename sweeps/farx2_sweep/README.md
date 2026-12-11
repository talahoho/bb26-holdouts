# Sweep 2: farx with d = 8, mirrored search, seed 2, over the whole undecided list (2026-12-09 to 2026-12-10)

Tool: `../farx_sweep/src/farx.cpp` (binary from `../farx_sweep/build.sh`), same proof system and checker as the first farx sweep (`tools/deciders/far_check.py`).
Setting: `d=8 mirror=1 seed=2 conf=10000 a0=1 sym=0 k.stable=2 k.simplify=0`. The first farx sweep used d6 and d7 with the unmirrored search and seed 0; the mirrored search and d8 gave different proofs in pilots.
Input: the 367,257 machines still undecided after sweep 1 (frozen in `results/f8m/input.tsv.gz`, so restarts never shift chunks). Every machine, no class filter. Driver `sweep.py` (resumable, 500-machine chunks), aggregation `report.py`.

## Result: 1,956 new non-halting proofs, 0 rejected; 365,301 machines remain undecided

51.5 core-hours, 38 proofs per core-hour (0.5 s per machine), yield 0.533%. All certificates re-checked by `report.py` with `far_check`; 300 randomly chosen proved machines simulated 2e7 steps without halting; no machine is proved by two sweeps and none is a halter.

| tape-growth class | machines | proved | yield |
|---|---|---|---|
| log | 142,198 | 1,867 | 1.31% |
| sqrt | 169,481 | 85 | 0.05% |
| cbrt | 55,578 | 4 | 0.01% |

(Classes are in `../../data/growth_class_389503.tsv.gz`; the sweep itself ignored them.) Pilot estimate on 600 random machines was 0.33%, the sweep gave 0.53%.
Files: `results/f8m/certs.jsonl.gz`, `results/f8m/chunks.tsv`, `REPORT.txt`, proof list `../../data/nonhalting_proved_farx2.tsv`. Per-chunk files are kept locally (git-ignored).
Rejected as sweeps: farx with simulation prefix (start from the configuration after T = 1e4 or 1e6 steps, 0 of 600), d5 with 30,000 conflicts (1 of 600), d6/d7 mirrored (1 of 600 each); n-gram CPS with history (C++ port, 0 of 300), block-DFA, block CPS, bcps_h, RepWL, RepWL-mod, CTL, backward, WFAR n = 8 (0 of 45 to 400 random survivors each).
