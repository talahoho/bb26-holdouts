# bdfa6 sweep: the closure with a late start (2026-12-31)

**Result: 1,440 non-halting proofs** (0.53%) on 272,482 undecided machines (the survivors of the bdfa5 sweep), 7.6 core-h, about 3 h 50 min wall on 2 cores
(189 proofs per core-hour, about 380 per wall hour). All 1,440 certificates accepted by `tools/deciders/blockdfa_pds_check.py`.

## What is new against bdfa5
* **Late start (`st`).** Until now the invariant had to contain the blank starting configuration and everything after it. With `st=n` the machine is first
  run for 1 + n block steps, the history DFA and the exact stack are read off that configuration, and the closure starts there. The one-off behaviour of
  the start no longer has to fit the abstraction. The checker replays the prefix itself (no halt in it) and requires the reached configuration to be
  covered, so the claim is unchanged: the machine never halts from the blank tape.
* **Block phase (`ph`).** The head starts on cell `ph` of its block (a blank tape allows any alignment).
* **State folding (`fo`, `fk`).** Beyond `fo` DFA states a new history state is merged with an earlier one that agrees on a coarse key.
  Search only: the checker reads the edge tables.
* A new setting search over these together with larger caps (`S` up to 15,000).

The engine also accepts `rs=1` (prefix leaves tags and register at 0; the checker supports it). It added nothing in pilots and no rung uses it.

## Setting
One setting for every machine: `ladder.txt`, 45 lines tried in order, first proof wins. No time limits, so the run is deterministic.

## Yield
| Ladder prefix | 1 | 2 | 3 | 5 | 10 | 15 | 20 | 25 | 30 | 35 | 40 | 45 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Proofs | 113 | 180 | 247 | 365 | 804 | 973 | 1,110 | 1,203 | 1,329 | 1,362 | 1,408 | 1,440 |

Every one of the 45 settings won at least one machine. By growth class: sqrt 933 of 150,162 (0.62%), log 425 of 67,819 (0.63%), cbrt 82 of 54,501 (0.15%).
DFA states: median 1,256, 90% under 5,883, max 14,952. NFA transitions: median 18,781, 90% under 65,103, max 193,148.
Wins by block size: 1: 744, 2: 351, 3: 213, 4: 15, 6: 117. Wins by `st`: 500: 123, 1,000-2,000: 16, 3,000: 618, 8,000: 12, 20,000: 365, 60,000: 125,
100,000: 115, 300,000: 66 (every rung has a late start). Mirrored settings won 74.

**How much the late start adds:** the ladder with `st` and `ph` removed (rerun on the proved machines only) still proves 853 of the 1,440. So 587 (41%) need
the late start; the rest come from the wider settings (larger caps, block sizes, new tag combinations).

## Run, resume, verify
```
g++ -O3 -march=native -std=c++17 -o bdfa6 bdfa6.cpp      # the sweep used a profile-guided build of the same source; same output
python3 sweep.py run          # skips finished chunks
python3 sweep.py status
python3 sweep.py collect      # results/proofs.tsv
python3 verify.py ladder.txt results/proofs.tsv.gz /tmp/verified.tsv
```
`results/manifest.json` holds the hashes of ladder, engine and frozen input. Chunk files and the frozen input are not committed.

## Checks done
* 1,440 of 1,440 certificates re-derived and accepted (`results/verified.tsv.gz`).
* Before the sweep: certificates from every rung accepted (129 certificates), the full ladder on all 8,290 known halters gave 0 proofs, and the
  profile-guided and plain builds gave identical output on 300 machines.
* A separate review agent tried to make the checker accept a halting machine (engine certificates for 1,500 random machines, 547 halting within 3,000
  steps; 3,966 altered certificates on halting mutants): none accepted. Long prefixes before a halt were not exercised by that test.
* `tests/bdfa6_test.py`, plug-in `bdfa6` in the decider contract test.

## How the ladder was designed (`design/`: records of pilot scripts; they expect pilot files that are not committed)
1. Screens on 3,254 undecided machines one transition away from a bdfa-proved machine. Top bdfa5 settings without a late start: 0 proofs;
   the same with `st=5000`: 23.
2. All bdfa4 and bdfa5 settings with `st` added, variants (block size, caps, folding, `st` values), then two rounds of mutation search (about 2,300 settings in
   all).
3. The 59 settings of a greedy cover re-measured on random survivors, ordered by new proofs per second, cut at 45.

Estimate before the sweep: 1,200-1,500 proofs (sweep: 1,440). Little or nothing: resetting tags at the start (`rs`), block phase, `st` above 100,000 on
otherwise identical settings.
