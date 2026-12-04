# Stage 2t (2026-11-17/18): untried parameter grids of existing deciders. 124 -> 128 Proved (4 new)

Branch `decider-expansion`. New tool `tools/param_sweep.py` (resumable, rung-major, `--budget`, `--ids`, `--rungs`; rows in `list/param_sweep_2t.tsv`), new tiers in `tools/decide.py` (`bcps_h3`, `bcps_h4`, `bcps_h5`, `blockdfa3`, `proof2t`). Every proof was accepted by the independent checker (`bcps_h_check`) before it counted; recorded through `decide.py <id> --tier proof2t --no-external`.

## New proofs (certificate kind `bcps_h`, block CPS with history)
| machine | rung | contexts |
|---|---|---|
| **500270** | b=9 n=3 LRU 12 (also LRU 24 at b 9 and 10, n=4 b=6 LRU 12) | 47,103 |
| **500480** | b=13 n=3 LRU 12 (also b=16) | 6,345 |
| **500286** | b=14 n=3 LRU 12 (also LRU 6 at b=14, LRU 12 at b=16) | 91,723 |
| **500053** | n=4 b=3 fixed history 1 (also b=4, b=5) | 92,444 |

## Sweeps run (362 undecided machines at start; full rows in `list/param_sweep_2t.tsv`, repo only, 1.8 MB; compact per-machine table `list/param_sweep_2t_compact.tsv`, 27 KB, also in the project as `claude/data/param_sweep_2t_compact.tsv`; about 18,000 runs)
| grid | parameters (all untried before) | machines | rungs done | result |
|---|---|---|---|---|
| `bcps_h3` | block CPS + history, n=3, **b in {9, 11, 13, 14, 16}** x (fixed 1, LRU 12), 20 s, 400k ctx | 362 | 10 of 10 | 3 new (500270, 500480, 500286) |
| `bcps_h5` | n=3, **LRU depth 6 and 24** at b in {9, 10, 12, 14, 16} and LRU 12 at b=15, 20 s | the 282 that were LIMIT (not HALT_REACHABLE) in some `bcps_h3` rung | about 2,100 of 3,100 pairs (rungs 0 to 6 of 11; b=12/14/16 at LRU 24 and b=15 not run) | 0 new machines (re-proves 500286 at LRU 6, 500270 at LRU 24) |
| `bcps_h4` | **n=4**, b in {3, 4, 5, 6, 8} x (fixed 1, LRU 12), 30 s, 800k ctx | same 282 | 9 of 10 rungs (b=8 LRU 12 not run; b=8 fixed 1 done) | 1 new (500053), plus re-proves 500270 |
| `blockdfa3` | `blockdfa` with **b in {3, 5, 10}**, (mnc, mod) in {(4,4), (3,6), (5,2)}, (len1, len2) in {(4,2), (1,3), (3,3)}, 60k states / 100k tuples, 5 s | 362 | 27 of 27 | **0** of 9,774 runs (2,344+ LIMIT, rest HALT_REACHABLE) |

## General findings
* **Block CPS with history is still the productive family** (both stage 2l and 2t gains came from it). Gains need an **n = 3 or 4 window together with big blocks (b 9 to 16) and LRU history, or n = 4 with small blocks (b 3 to 5) and fixed history 1**. Fixed history 1 at b >= 9 proved nothing; LRU needs depth >= 6 (6, 12, 24 all work where they work; depth did not change which machines closed).
* Larger b does not monotonically help: HALT_REACHABLE_IN_ABSTRACTION falls with b (190 at b=9 to 95 at b=16 for LRU 12) but turns into LIMIT, not proofs. The four new machines closed at the first b where the abstraction avoided a halting context; the remaining LIMIT machines look like growth that these windows do not cap (the checker cap b <= 16 was not the limiting factor).
* n = 4 closes at small b with only 28 to 111 LIMITs per rung on the 282-machine subset, but the cost per rung is several times n = 3; b = 8 is already mostly HALT_REACHABLE or LIMIT.
* **blockdfa is saturated** at these parameters: moduli 4 and 6, counts up to 5, other history splits and block sizes 3, 5, 10 add nothing over the 2f / 2l grids. Do not re-run it with small variations.
* Not run (no reason to expect a gain): FAR above d = 6, repwl3 / repwlmod larger b (0 in earlier stages), ctl, wfar.

## Not run: `tests/run.py` and the rest
See the end of this file for the test status line.

## Next
1. Finish `bcps_h5` (b=12/14/16 at LRU 24, b=15) and `bcps_h4` b=8 LRU 12: `python3 tools/param_sweep.py --grid bcps_h5 --out list/param_sweep_2t.tsv --budget 500 --ids <LIMIT ids>` (resumable).
2. `bcps_h` n=4 at b 9 to 12, n=5 at b <= 4 (cost grows; use `--budget` slices of 500 s, 2 jobs: about 1,200 rung runs per slice for n = 3).
3. Items 1 to 3 of `HANDOFF_AFTER_2R.md` (busycoq `./decider`, C++ rwlacc core, UBRRBA) are unchanged.

Test status after stage 2t: `python3 tests/run.py`: 689 checks, 0 failed; `registry.py validate`: 157 records, 0 errors.
