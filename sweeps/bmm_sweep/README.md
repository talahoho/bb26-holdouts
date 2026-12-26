# bmm sweep: block-macro halting search over the whole undecided list

One setting of one engine over every machine, run once (2026-12-11).

**Update 2026-12-12 (tools only, no re-sweep):** `bmm` now certifies non-halting behaviour. The 4 machines of status 5 below (149809, 161372, 211174, 286035) are late run-aways over blank tape: the plain simulator `tools/cyc.c` reaches the run-away at steps 168,149,446 / 157,528,917 / 3.1e10 / 5.2e11, `hl2` and the updated `bmm` give certificates, and `tools/cycler_check.py` accepted them by replay (see `data/runaway_certificates.tsv`, `data/nonhalting_proved_runaway.tsv`). The updated engine also reports in-place cycles (status 6) and translated cycles (status 7), with a certificate in a seventh output column; results of the sweep itself are unchanged (the same step counts for every halter; the sweep was not rerun, so statuses 6 and 7 were not looked for on the whole list). Details: `docs/TOOLS.md`.

| | |
|---|---|
| Engine | `src/bmm.cpp`: batch block-macro machine for 2-state 6-symbol machines. The tape is two stacks of (block, count) runs; one macro step enters one block; a run of identical blocks is crossed in one step when the head leaves on the far side in the state it entered with. A halt is an exact step count. |
| Setting | block size 24 cells, head starts at cell 12, 17,000,000 macro steps (a work budget, so reruns are identical). Table limits: 32,768 distinct blocks, 2,000,000 steps inside one block. |
| Input | `results/input.tsv.gz`: the 365,291 undecided machines (`data/undecided_current.txt.gz` before this sweep) plus 10 further list machines (lines 299156, 299163, 299166, 299234, 299241, 299245, 299307, 299316, 299319, 299356), shuffled with seed 20261211. 365,301 machines in 183 chunks of 2,000. |
| Cost | 23,796 core-seconds (6.6 core-hours); about 3.3 hours wall on 2 cores. Mean 0.065 s per machine. |
| Yield | **1,925 halters**, all confirmed (below). |

All counted results come from this single full-list run (`run/`, not stored; per-machine rows in `results/chunks.tsv.gz`, halters in `results/hits.tsv`). The pilots that chose the setting (a few hundred random survivors, the known halters, and the 10 further machines) are not counted.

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

## Reproduce

```
./build.sh                                  # clang++ or g++
python3 sweep.py init                       # freezes results/input.tsv.gz (already frozen here)
python3 sweep.py run --workers 2            # resumable; chunks are atomic
python3 sweep.py collect                    # results/chunks.tsv.gz, results/hits.tsv
python3 confirm.py results/hits.tsv results/confirmed.tsv 2 && python3 confirm2.py results/confirmed.tsv
```
`tests/bmm_test.py` compares the engine with a plain simulator on random machines and known halters.
