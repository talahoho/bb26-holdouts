# cascr sweep: Cascade window-memo halting search, one setting over every undecided machine

**Status: finished 2026-12-21 (all 1,804 chunks).**

| | |
|---|---|
| Engine | `src/cascr.cpp` (copy of `tools/cascr.cpp`: head-centred window memo, exact chain rule) |
| Setting | `cascr CODE 1 6 24 18 8 1`: 1 s, fixed radius 8, hashbits 18, chain rule on; identical for every machine |
| Input | `results/input.tsv.gz`: 360,745 undecided machines, shuffled (seed 20261218), 1,804 chunks of 200 |
| Cost | about 100 core-hours (1 s per machine); 50 h of running time on 2 cores, but the container restarted six times, so wall time was far longer (the driver resumes, no chunk lost) |

## Choice of setting (pilots, not counted)
400-2,000 random undecided machines, 1 s each: radius 8 found 5 halters in 2,000, radius 10 four, radius 14 three (8 distinct in all, so radii find different machines). The adaptive tournament (kmin 6 kmax 24 or 8-14) did worse than fixed radius 8 on the known halters (2-4 of 7 against 5 of 7). Hash table size (2^14 to 2^22) made no difference to reach in 1 s. Predicted yield about 0.25%; the real yield was 0.146%.

## Yield (360,745 machines; all 525 halters independently confirmed)
| Outcome | Machines |
|---|---|
| Halted, exact step count | 525 (135,062,451 to 6.9e13 steps; 308 below 1e9, 180 at 1e9-1e10, 37 above) |
| Time limit (status 0) | 360,219 |
| Tape bound (status 9) | 1 |

Decisions per hour: 525 halters in about 100 core-hours is 5.3 per core-hour, 10.5 per hour on 2 cores. **None of the 525 was already in `data/halters.txt`.** cascr has no cycle detection, so this sweep decided no non-halters (cyclers are covered by `cyc`, `hl2`, `bmm`).

## What counts
* **525 halters confirmed** (518 below, 7 by bmm) with the exact step count by another engine (`confirm3.py`; `results/confirmed.tsv`, `confirmed2.tsv`, attempts in `*.tried`): plain `fast2` 501 (cap 100 s, and 700 s for the 28 longest), acck `b=-6` or 12/6 11, Cascade windows 6. No mismatch anywhere. All added to `data/halters.txt`.
* **The last 7** (1.3e12 to 6.9e13 steps: 12337, 264328, 374430, 310996, 251255, 123713, 138886) were confirmed by `sweeps/bmm_sweep` bmm, `bmm run b phase macro CODE`, with settings tuned per machine (`results/confirmed_bmm.tsv`): reach per macro step was measured for b = 5..32 and phases 0..3 at 3e7 or 3e8 macro steps, the best (b 8 or 9) was run with 3e9 to 1.3e11 macro steps (3 s to 15 min each). Exact step counts equal the cascr claims. Plain, acck and Cascade had failed on them within their caps.
* 3 of the 518 have two undefined cells (370876, 313225, 297618): `results/halters_multi_undefined.tsv` (also in the central `data/halters_multi_undefined.tsv`) (halting cell from plain simulation, cross-checked by a cascr variant test with the other cell defined).

## Run
```
./build.sh
python3 sweep.py init              # only once (input exists)
python3 sweep.py run --workers 2   # resumable; chunks are atomic
python3 sweep.py status
python3 sweep.py collect           # results/chunks.tsv.gz, results/hits.tsv
python3 ../hlw_sweep/confirm3.py results/hits_full.tsv results/confirmed.tsv plain:100 2
```
(`hits_full.tsv` = id, machine, steps from `hits.tsv` and `input.tsv.gz`.)
