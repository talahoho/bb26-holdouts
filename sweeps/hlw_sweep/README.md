# hlw sweep: hashlife halting search, one setting over every undecided machine

**Status: finished 2026-12-15 (all 1,817 chunks, no failed batch).**

| | |
|---|---|
| Engine | `src/hlw.cpp`: batch form of the `tools/hl2.cpp` two-sided unbounded hashlife, with a two-way 16-byte memo |
| Setting | `calls=16000000 l0=12 phase=40000 mb=23 memo=23 linw=1024 lins=20000`, identical for every machine: no filters, no stages, no clock |
| Input | `results/input.tsv.gz`: 363,365 undecided machines plus the 7 earlier-work machines no whole-list sweep had decided (299156, 299166, 299234, 299245, 299307, 299316, 299319), shuffled with seed 20261213; 1,817 chunks of 200 |
| Cost | 121 core-hours (about 1.2 core-seconds per machine), about 61 hours wall on 2 cores (a little over the 60 h budget; the container restarted twice and the driver was resumed, no finished chunk lost), 0.7 GB per worker |

The setting was chosen in pilots so that five of the seven earlier-work machines halt inside the budget (299156, 299166, 299245, 299307, 299319);
pilot results are not counted.  299234 (a ternary counter needing about 4e8 run-length macro steps) and 299316 (a block-DFA non-halting
proof, not a halting question) are out of reach of this engine at an affordable flat budget.

## Last 70 claims: `tools/cascr.cpp` (2026-12-17)
New engine `tools/cascr.cpp` (Cascade head-centred window memo, adaptive window radius by timed tournament, exact "chain rule" for fixed-point windows; description in the file header, tests `tests/cascr_test.py`). Pass 1: every remaining claim, tournament k = 6..24, 90 s each. Pass 2: longer tournament runs (up to ~25 min) for claims whose pass-1 progress put them within ~7x. Machine 218638 (wide tape, 3-cell sweeps) needed the chain rule: about 10x faster than without, halted at 2,488,248,191,190 steps in 40 min. **33 of the 70 reproduced at exactly the claimed step count** (`results/confirmed_cascr.tsv`); no mismatch. **The other 37 were then confirmed too** (`results/confirmed_cascr2.tsv`): the tournament with big tables was the slow part. A fixed radius with a small table (2^20 slots, cache-friendly) halted 20 of them within 20 s each, longer runs (up to 1 h) the rest; the narrow counter machines (tape ~20 cells) need radius 8 (any radius >= 10 covers the whole tape and degenerates to plain simulation). All 70 are in `data/halters.txt`. Earlier text:  in `data/halters_claims_hlw.tsv` (second engine hl3 or none): 66 of the 70 machines are narrow binary-counter-like machines whose time is exponential, and Cascade progress is about linear in time, so targets above ~1e15 steps need >1 h each and are treated as prohibitive.

## Run
```
./build.sh
python3 sweep.py run --workers 2     # resumable; chunks are atomic
python3 sweep.py status
python3 sweep.py collect             # results/chunks.tsv.gz, results/hits.tsv
python3 confirm.py results/hits.tsv results/confirmed.tsv 2
```
Tests: `tests/hlw_test.py` (in `tests/run.py`).

## Yield (363,372 machines, one setting)
| Outcome | Machines |
|---|---|
| Halted (exact step count) | 2,477, of which 5 were the already-known targets (299156, 299166, 299245, 299307, 299319, all at their known step counts) and **2,472 new** |
| Non-halting certificate (status 5/6/7) | 156 (2 run-away, 1 in-place, 153 translated window) |
| Budget used up (status 0) | 321,771 |
| Node table full (status 2) / level cap (status 8) | 38,599 / 369 |

299234 and 299316 stayed undecided, as predicted. Under the working-list rule (only whole-list sweep results count) they are not counted; their single-machine results are kept in `data/single_machine/`.

## What counts (only independently confirmed results are in the data files)
* **Halters**: each halter was re-run with another engine and the exact step count compared (`confirm.py`, `confirm2.py`, `confirm3.py`; results in `results/confirmed*.tsv`, attempts in `results/confirmed_r3.tsv.tried`). No mismatch anywhere.
  * **all 2,472 new halters are confirmed (2,402 as below, plus 70 by `tools/cascr.cpp`, see the section on the last 70 claims) by an independent engine and are in `data/halters.txt`**: plain C 956 + `tools/fast2.c` 303 (plain simulation, 1,259 in all; the faster simulator reaches about 2e11 steps in 600 s), bmm 348, acck 652, Cascade 145 (these per-engine counts add up to 2,404 because they include the 2 known-target rows that confirm.py also checked; exact rows are in the .tsv files).
  * **After the first confirmation rounds 70 were not confirmed independently** (2.5e12 to 3.7e16 steps) and are listed in `data/halters_claims_hlw.tsv`: 20 agree with a second hashlife implementation (`tools/hl3.cpp`, same family), 50 with nothing.
  * 957 of the independently confirmed halters also agree with `hl3`.
* **Non-halting**: all 156 certificates were re-checked with `tools/cycler_check.py` (`results/nonhalting_certs.tsv`, `results/recheck.tsv`): 148 accepted after full replay (110 with the default 4e9 cap, 38 more with a 3e11 cap), **added to `data/nonhalting_proved_hlw.tsv`**. 8 need replays above 2.5e11 steps and stay unproved claims.

## How the long halters were confirmed (what worked)
Order of rounds (each one setting over everything still unconfirmed, `confirm3.py SPEC`): plain simulation (`fast2`, 700 s cap) for 301 claims up to 1e11 steps (all confirmed, about 10 core-h); acck `b=-6` 40 s then 200 s (571 in all, 5 to 145 s each when it works; the 40 s budget was too short); acck at b=12/6, 20/10, -5 (24); Cascade windows 16x16 (42), 24x24 (50), 20x20 (32), 12x12 (12), 22x22 (4), 10x10 (1), 15-25 s each; 18x18 gave nothing and windows of 27-30 fail at once; bmm, acck b=8, -7, -8, 16, 24 gave nothing more.
Pilot (20 random long halters, 10 s each): bmm at block sizes 6-28 solved 2, acck 4, Cascade 2, hashlife variants `hl3` 19, so one block-macro setting is a poor second engine for these.
Validation of the new tool: `tests/fast2_test.py` (3,000 random machines against `fast.c`, exact maxsteps boundary, recorded long halters, no halt on 60 proved non-halting machines).

## Run
```
./build.sh
python3 sweep.py run --workers 2     # resumable; chunks are atomic
python3 sweep.py status
python3 sweep.py collect             # results/chunks.tsv.gz, results/hits.tsv
python3 confirm.py results/hits.tsv results/confirmed.tsv 2
```
Tests: `tests/hlw_test.py` (in `tests/run.py`).

## Yield (363,372 machines, one setting)
| Outcome | Machines |
|---|---|
| Halted (exact step count) | 2,477, of which 5 were the already-known targets (299156, 299166, 299245, 299307, 299319, all at their known step counts) and **2,472 new** |
| Non-halting certificate (status 5/6/7) | 156 (2 run-away, 1 in-place, 153 translated window) |
| Budget used up (status 0) | 321,771 |
| Node table full (status 2) / level cap (status 8) | 38,599 / 369 |

299234 and 299316 stayed undecided, as predicted.

## What counts (only independently confirmed results are in the data files)
* **Halters**: `confirm.py` / `confirm2.py` re-ran each halter with another engine and compared the exact step count (`results/confirmed*.tsv`, no mismatch anywhere).
  * 1,387 new halters were confirmed by plain C (956), bmm (348), acck (81) or Cascade (4): **added to `data/halters.txt`** (1,387).
  * 977 more were confirmed only by `tools/hl3.cpp` (hashlife with another leaf size and branching, different code from hlw but the same family): **not counted**, listed in `data/halters_claims_hlw.tsv`.
  * 108 (steps up to 3.6e15) are not yet confirmed by anything: also in `data/halters_claims_hlw.tsv`, second engine `none`.
* **Non-halting**: all 156 certificates were re-checked with `tools/cycler_check.py` (`results/nonhalting_certs.tsv`, `results/recheck.tsv`): 148 accepted after full replay (110 with the default 4e9 cap, 38 more with a 3e11 cap), **added to `data/nonhalting_proved_hlw.tsv`**. 8 need replays above 2.5e11 steps and stay unproved claims.
* Pilot finding for confirmation: for the long halters (above 1e10 steps) the block-macro engine bmm solved only 2 of 20 at any block size 6-28 within 10 s, acck 4, Cascade 2, but hl3 19, so a single block-macro setting is a poor second engine for these; acck with `b=-6` was the best independent one.

## Run
```
./build.sh
python3 sweep.py run --workers 2     # resumable; chunks are atomic
python3 sweep.py status
python3 sweep.py collect             # results/chunks.tsv.gz, results/hits.tsv
python3 confirm.py results/hits.tsv results/confirmed.tsv 2
```
Tests: `tests/hlw_test.py` (in `tests/run.py`).

`confirm2.py rest.tsv out.tsv hl3|indep` is the second confirmation pass (see its header).
