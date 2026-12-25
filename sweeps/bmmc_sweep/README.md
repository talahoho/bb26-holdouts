# bmmc sweep: block-macro halting search with a symbolic excursion memo (2026-12-22 .. 2026-12-24)

One decider setting over every undecided machine (360,222 on 2026-12-21). Purpose: decide machine 299234 (halts at 14,824,162,199,562,910 steps, earlier a single-machine result) by a whole-list sweep, and find every halter of the same kind (sqrt-class tapes whose halt needs about 3.5e8 block-macro steps).

## Setting

`bmmc` (`src/bmmc.cpp`, built by `build.sh`): the `bmm` engine (tape = two stacks of (block id, run count); one macro step enters a block; a run of identical blocks is crossed in one chain step) plus

* a **symbolic excursion memo**: key = the top 3 runs of each stack (block id and exact count if < 64, otherwise a symbolic parameter); entry = the result of a virtual simulation until a step would read or push below that window (at most 2048 virtual macro steps). Counts are affine forms c + sum a_j n_j and step counts alpha + sum beta_j n_j (128-bit), so one entry applies to every value of the parameters. Entries are applied only if they fit in the remaining macro budget, so the result is identical to plain `bmm` at the same budget (`BMC_W=0` switches the memo off);
* a **prune rule**: at macro step 2^20 abandon (status 8) if the largest run count is < 5000 (the log-type halters never show a long run so early; this removes 301,489 machines at 1/7 of the cost);
* `bmm`'s run-away, in-place cycle and translated cycle (Lin window) detection.

Block size 8, phase 0, macro budget 4e8; memo from macro step 2^20 (`sweep.py` has the environment: `BMC_W=3 BMC_EMAX=2048 BMC_FROM=1048576 BMC_PRUNE_AT=1048576 BMC_PRUNE_CNT=5000`). 181 chunks of 2000 machines, `python3 sweep.py init|run|status|collect`; `run/` (per-chunk files) is not committed.

## Input, yield, cost

Input `data/undecided_current.txt.gz` of 2026-12-21 (`results/input.tsv.gz`, 360,222 machines). Cost 61,184 core-seconds (17 core-h; 0.17 core-s per machine, plain `bmm` at the same budget: 4 s per machine).

| status | machines |
|---|---|
| 1 halt | 3,050 |
| 7 translated cycle (Lin window) | 33 |
| 5 run-away | 1 |
| 8 pruned (largest run < 5000 at 2^20 macro steps) | 301,489 |
| 0 budget (4e8 macro steps) used up | 53,838 |
| 2 block table full | 1,747 |
| 3 run stack full | 64 |

3,050 halters (up to 2.2e16 steps, almost all above 1e11) and 34 non-halting certificates were new. **299234 halts at exactly 14,824,162,199,562,910 steps (346,499,589 macro steps; 0.06 s with the memo, 6 s without)**. About 180 decisions per core-hour (plain `bmm`: 13). The 100 h budget was not needed. Raising the budget from 4e8 to 3.2e9 macro steps decides about 1% of the survivors, at about 17 decisions per core-hour (pilot on 134 survivors), so it is not part of this sweep.

## Verification

* **Halters (3,050).** Tier 1: `bmmc` with the memo off (`BMC_W=0`) reproduces status, exact steps and macro count for every one. Tier 2, a second engine, exact step count agreeing: `acck` block macro / hashlife for 2,944 (`acck b=-6` 1,819, `acck b=20` 1,125), plain `fast2` 1, `hl2` 1, and **`tools/bmx.cpp` for the last 104** (the largest, 1.4e13 .. 8.5e15 steps, out of reach for acck/hl2/hl3/casc within 120 s; `bmx` b=6 phase 3 for 101, b=8 phase 4 for 3). `bmx` is a from-scratch block-macro simulator with chain steps and nothing else (no memo, no pruning, no cycle logic; shares no code with `bmm`/`bmmc`), validated on 150 known halters (150/150) and on 299234 at block sizes 6, 8, 10, 12. Per machine: `data/bmmc_halter_confirmation.tsv`. `bmx` is a second *implementation* with other block sizes and phases, but of the same family of method as `bmm`: the 104 are confirmed by it and by tier 1, not by a hashlife-type engine.
* **Non-halting (34).** All 34 certificates (33 translated-window, 1 run-away, `data/bmmc_cycle_certificates.tsv`) are accepted by `tools/cycler_check.py`. The window closure is checked by the checker itself; where the step count t is above its replay limit (4e9) reachability is checked with `--reach-bmx 1500000000`: `bmx` must stop at exactly step t and the state, the window cells and the blank tail must agree (t up to 2.3e14; the run-away 180831 at t = 3.1e15). Positive and negative controls (changed window cell, wrong state, t+1, t-1, wrong direction): `tests/bmmc_test.py`. (`--reach-cascr SECS` does the same with `tools/cascr.cpp`; it reached only the smaller-t certificates within 900 s per radius.)

Both new checks show a halting step count or a configuration at step t, so they rest on `bmx` being right; its agreement with `bmmc`, `acck`, plain replay (3 step counts), `fast2` and the other 150 known halters is the evidence.

## Results (committed)

`results/hits.tsv` (halters: id, code, steps, macro steps), `results/cycles.tsv` (34 certificates), `results/chunks.tsv.gz` (all statuses), `results/confirmed.tsv`, `results/input.tsv.gz`. Entered into `data/halters.txt` (3,050), `data/nonhalting_proved_bmmc.tsv` (34), `data/halters_multi_undefined.tsv` (the central list; this sweep's 43 halters with two or more `---` cells, halting cell found by `bmx`, are also in `results/halters_multi_undefined.tsv`).

## Reproduce

```
./build.sh && python3 sweep.py init && python3 sweep.py run        # resumable; then: python3 sweep.py collect
python3 confirm.py results/hits.tsv results/confirmed.tsv 2         # tier 1 + second engine; CONFIRM_FULL=1 for a longer ladder
g++ -O3 -march=native -o bmx ../../tools/bmx.cpp && ./bmx CODE 6 3 900000000   # exact halt count, second implementation
python3 ../../tools/cycler_check.py --results CERTS --reach-bmx 1500000000
```
