# bmm sweep: block-macro halting search over the whole undecided list

One setting of one engine over every machine, run once (2026-12-11).

**Update 2026-12-12 (tools only, no re-sweep):** `bmm` now certifies non-halting behaviour. The 4 machines of status 5 below (149809, 161372, 211174, 286035) are late run-aways over blank tape: the plain simulator `tools/cyc.c` reaches the run-away at steps 168,149,446 / 157,528,917 / 3.1e10 / 5.2e11, `hl2` and the updated `bmm` give certificates, and `tools/cycler_check.py` accepted them by replay (see `data/runaway_certificates.tsv`, `data/nonhalting_proved_runaway.tsv`). The updated engine also reports in-place cycles (status 6) and translated cycles (status 7), with a certificate in a seventh output column; results of the sweep itself are unchanged (the same step counts for every halter; the sweep was not rerun, so statuses 6 and 7 were not looked for on the whole list). Details: `docs/TOOLS.md`.

| | |
|---|---|
| Engine | `src/bmm.cpp`: batch block-macro machine for 2-state 6-symbol machines. The tape is two stacks of (block, count) runs; one macro step enters one block; a run of identical blocks is crossed in one step when the head leaves on the far side in the state it entered with. A halt is an exact step count. |
| Setting | block size 24 cells, head starts at cell 12, 17,000,000 macro steps (a work budget, so reruns are identical). Table limits: 32,768 distinct blocks, 2,000,000 steps inside one block. |
| Input | `results/input.tsv.gz`: the 365,291 undecided machines (`data/undecided_current.txt.gz` before this sweep) plus the 10 machines that earlier single-machine work had decided (lines 299156, 299163, 299166, 299234, 299241, 299245, 299307, 299316, 299319, 299356), shuffled with seed 20261211. 365,301 machines in 183 chunks of 2,000. |
| Cost | 23,796 core-seconds (6.6 core-hours); about 3.3 hours wall on 2 cores. Mean 0.065 s per machine. |
| Yield | **1,925 halters**, all confirmed (below). 1,922 are new to `data/halters.txt`. |

All counted results come from this single full-list run (`run/`, not stored; per-machine rows in `results/chunks.tsv.gz`, halters in `results/hits.tsv`). The pilots that chose the setting (a few hundred random survivors, the known halters, and the earlier-work targets) are not counted.

## Outcome by status

| status | machines | meaning |
|---|---|---|
| 1 halt | 1,925 | exact step count |
| 0 budget used up | 219,466 | undecided |
| 2 block table full | 128,618 | more than 32,768 distinct blocks: undecided |
| 4 more than 2e6 steps inside one block | 15,288 | undecided |
| 5 head runs away over blank tape | 4 | machines 149809, 161372, 211174, 286035; engine claim at the time of the sweep; since 2026-12-12 certified (see the update above) |

Halting counts range from 1.4e8 to 5.3e13 steps (log10 8: 182, 9: 110, 10: 150, 11: 490, 12: 877, 13: 116). By growth class: sqrt 1,814, cbrt 86, log 25.

## Confirmation

`confirm.py`: every halter was re-run with `tools/hl2.cpp` (unbounded hashlife, a different engine family) and, up to 4e9 steps, with plain C (`tools/fast.c`). 1,875 were reproduced by `hl2` with the same exact count within 120 s; plain C agreed on all 252 within its range and failed on none. The remaining 50 were reproduced by `tools/acck.cpp` (a separately written macro engine, other block sizes and phases) with the same exact count (`confirm2.py`). Result per machine: `results/confirmed.tsv`. The halters above 5e10 steps therefore rest on two engines, not plain simulation (a plain run of 5e13 steps is out of reach).

## Earlier-work targets

The 500000-500500 work decided 16 machines that are on this list. Ten of them were added to the data by single-machine runs, not by any sweep. This sweep decided three of them without being told: 299163 (398,807,144 steps), 299241 (5,627,621,117,811) and 299356 (8,315,065,337,087). Seven are still not decided by any whole-list sweep:

| line | decided as | known | why this setting missed it |
|---|---|---|---|
| 299156 | halts, 3,398,524,063 steps | tools/fast.c | block table full (32,768 blocks) after 6.4e4 macro steps |
| 299166 | halts, 10,708,158,348 | tools/fast.c | budget: reached 5.3e8 steps in 17e6 macro steps |
| 299234 | halts, 14,824,162,199,562,910 | tools/acck.cpp | block table full at 2.1e9 steps |
| 299245 | halts, 27,489,368,396 | tools/acck.cpp | block table full at 4.2e5 steps (fresh hashlife parameters reach it in about 0.1 s; pilot only) |
| 299307 | halts, 2,791,790,408,479 | tools/hl2.cpp | block table full at 6.4e7 steps |
| 299319 | halts, 962,389,045,738 | tools/hl2.cpp | budget: reached 8.1e8 steps |
| 299316 | non-halting, block-DFA certificate | `data/certificates/blockdfa_299316.json.gz` | not a halting question: needs a proof sweep with block-DFA parameters |

Update 2026-12-21: the hlw sweep later re-found 299156, 299166, 299245, 299307 and 299319. Only 299234 and 299316 remain decided by single-machine work alone; under the working-list rule (only whole-list sweep results count) they are not counted and are kept in `data/single_machine/`.

## Reproduce

```
./build.sh                                  # clang++ or g++
python3 sweep.py init                       # freezes results/input.tsv.gz (already frozen here)
python3 sweep.py run --workers 2            # resumable; chunks are atomic
python3 sweep.py collect                    # results/chunks.tsv.gz, results/hits.tsv
python3 confirm.py results/hits.tsv results/confirmed.tsv 2 && python3 confirm2.py results/confirmed.tsv
```
`tests/bmm_test.py` compares the engine with a plain simulator on random machines and known halters.
