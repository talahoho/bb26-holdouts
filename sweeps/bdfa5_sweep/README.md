# bdfa5 sweep: one-sided pushdown closure with an exact window (2026-12-30)

**Result: 1,899 non-halting proofs** (0.69%) on 274,381 undecided machines (the survivors of the bdfa4 sweep), 10.6 core-h, 5 h 18 min wall on 2 cores
(179 proofs per core-hour, about 360 per wall hour). All 1,899 certificates accepted by `tools/deciders/blockdfa_pds_check.py`.

## What is new against bdfa4
The closure and the certificate are bdfa4's: a history-generated DFA over tagged blocks on one side, the other side exact as a saturated pushdown stack.
The history now has an **exact window**: the `wn` blocks (or, with `wr=1`, runs of equal blocks, counts capped at `wc`) next to the head are part of the
automaton state, and the run-length history rules see only what has left the window. `wi` updates the parity (bit 1) or the bag (bit 2) at once instead
of when a block leaves the window. `lf=1` processes the saturation queue last-in first-out: same fixed point, somewhat faster.

These keys only choose which DFA is tried. The checker tests closure from the certificate's DFA edges, so it needed no new logic: the only change is
that it ignores these keys in the rung string.

## Setting
One setting for every machine: `ladder.txt`, 80 lines tried in order, first proof wins. No time limits, so the run is deterministic.
51 lines use a window and 23 are mirrored. Other keys: `sweeps/bdfa3_sweep/README.md`.

## Yield
| Ladder prefix | 1 | 2 | 3 | 5 | 10 | 20 | 30 | 40 | 50 | 60 | 70 | 80 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Proofs | 74 | 131 | 230 | 359 | 652 | 916 | 1,242 | 1,459 | 1,609 | 1,736 | 1,830 | 1,899 |

Every one of the 80 settings won at least one machine. By growth class: sqrt 1,213 of 151,375 (0.80%), log 556 of 68,375 (0.81%), cbrt 130 of 54,631 (0.24%).
DFA states: median 613, 90% under 2,007, max 2,984. NFA transitions: median 7,223, 90% under 20,709, max 39,912.
Wins by block size: 1: 1,513, 2: 299, 3 and more: 87. Window settings won 1,249 (398 of them windows of runs), mirrored settings 664.

**How much the window adds:** the ladder with `wn wr wc wi` removed still proves 1,337 of the 1,899 machines (a rerun on the proved machines only).

## Run, resume, verify
```
g++ -O3 -march=native -std=c++17 -o bdfa5 bdfa5.cpp
python3 sweep.py run          # skips finished chunks
python3 sweep.py status
python3 sweep.py collect      # results/proofs.tsv
python3 verify.py ladder.txt results/proofs.tsv.gz /tmp/verified.tsv
```
`results/manifest.json` holds the hashes of ladder, engine and frozen input. Chunk files and the frozen input are not committed.

## Checks done
* 1,899 of 1,899 certificates re-derived and accepted (`results/verified.tsv.gz`).
* Before the sweep: every one of the 80 settings produced certificates the checker accepted (386 certificates), all 80 lines pass the checker's
  `parse_rung`, and the full ladder on all 8,290 known halters gave 0 proofs.
* The engine as frozen found the same 15 proofs, with the same first setting and automaton sizes, as the pilot build on 2,000 machines.
* `tests/bdfa5_test.py`, plug-in `bdfa5` in the decider contract test.

## How the ladder was designed (`design/`: records of pilot scripts; they expect pilot files that are not committed, and older engine variants)
1. Screens of new features against controls. Kept: the window. Dropped for little gain: a pair grammar (Re-Pair) over the block string, a product with a random DFA.
2. Mutation search (about 4,300 settings) on 3,109 undecided machines that are one transition away from a bdfa-proved machine.
3. Re-measurement of the best settings, with mirrored and cap variants, on 11,000 random survivors.
4. Greedy ordering by new proofs per second on those, 20,000 further random survivors and the screening set; cut at 80 lines.

Estimate before the sweep from the 20,000 random survivors: about 1,870 proofs (sweep: 1,899). That sample was also used in the ordering.
