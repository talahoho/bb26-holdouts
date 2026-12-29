# bdfa3 sweep: block-DFA ladder whose tags store a head register (2026-12-28/29)

**Result: 7,578 non-halting proofs** (2.63%) on 288,440 undecided machines (the survivors of the bdfa2 sweep), 2.4 core-h, 1.2 h wall on 2 cores
(about 3,100 proofs per core-hour, 6,200 per wall hour). All 7,578 certificates accepted by `tools/deciders/blockdfa_mem_check.py`.

## Setting
One setting for every machine: `ladder.txt`, 60 lines tried in order, first proof wins. No time limits, so the run is deterministic.

As in bdfa2, every written block carries a tag and automata over (block, tag) symbols are checked for closure. New here:

| Keys | Meaning | Read by the checker |
|---|---|---|
| `ex` = 5, 11, 12, 13, 15 | the tag stores the head register at the moment of writing (always, or only on a change / a turn) | yes |
| `rg`, `rg2` | two small memories in the register (turn and step counters, last symbols, `26` = parity of each symbol on the whole tape) | yes |
| `gf`, `gm`, `gs`, `wv`, `wv2` | a whole-tape sum in the register: each block contributes a value from its content and tag (symbol parities, writer parities, weighted counts mod m, ...) | yes |
| `wk` | when the writer history in the tag is updated | yes |
| `Ln Lm La Lz Rn Rm Ra Rz pm pmw wt bag bs br bk bm ht hk hm hp hx hs xs xm S T` | history automata and caps (search only; the history also tracks the `gf` sum per side) | no |

## What made the difference
**Blocks time-stamped with a whole-tape quantity.** The value of the register (mostly the parity of each symbol) is stored in the tag of the block being written.
* 7,471 of 7,578 proofs win on a setting whose tag stores the register; 5,621 use a whole-tape sum; 5,438 use symbol parity. All use block size 1.
* Pilot ablation of the best setting (47 of 4,000 machines): without the stored register 0, without the parity in the register 0, without the history side parities (`bag`) 47.
* Ordinary settings did not reach these machines: the whole-list input is what the bdfa2 ladder left.

## Yield
| Ladder prefix | 1 | 2 | 3 | 10 | 20 | 30 | 40 | 50 | 60 |
|---|---|---|---|---|---|---|---|---|---|
| Proofs | 1,734 | 3,004 | 3,670 | 5,587 | 6,145 | 6,532 | 6,872 | 7,224 | 7,578 |

By growth class: log 5,224 of 77,108 (6.77%), sqrt 2,222 of 156,367 (1.42%), cbrt 132 of 54,965 (0.24%).
Automaton states: median 621, 90% under 1,361, max 7,853.
The last ten rungs still added 354 proofs, so the ladder had not run out.

## Run, resume, verify
```
g++ -O3 -march=native -std=c++17 -o bdfa3 bdfa3.cpp
python3 sweep.py run          # skips finished chunks
python3 sweep.py status
python3 sweep.py collect      # results/proofs.tsv
python3 verify.py ladder.txt results/proofs.tsv.gz /tmp/verified.tsv
```
`results/manifest.json` holds the hashes of ladder, engine and frozen input. Chunk files and the frozen input are not committed.

## Checks done
* 7,578 of 7,578 certificates re-derived and accepted (`results/verified.tsv.gz`). Before the sweep, 141 of 141 pilot certificates were accepted.
* The full ladder on all 8,290 known halters before the sweep: 0 proofs.
* `tests/bdfa3_test.py`, plug-in `bdfa3` in the decider contract test.

## How the ladder was designed (`design/`: records of pilot scripts; they expect pilot files that are not committed, and the engine variants they screened are not kept)
1. Screens on 4,000 survivors of one new feature at a time, then mutation search (about 7,000 settings).
2. 455 candidates re-measured on 8,000 fresh machines and ordered greedily by new proofs per second over both samples; cut at 60 rungs (the last 12 of 72 doubled the cost for about 5% more).
3. Samples: the 72-rung order gave 2.45% on 4,000 machines not used in design; sweep (60 rungs) 2.63%.

The design was stopped early because of the session usage limit: no final held-out check of the 60-rung cut and no large-cap rungs
(27 large-cap settings added 5 machines on 11,588 ladder survivors).

Tried with little or nothing: history run-length over repeated words, markers that reset side parities, other clocks (turn counts, fresh cells, frontier turns),
one-side quantities (nearly as good as whole-tape ones but the same machines), birth and two-level stamps, sums over stored stamps, base-alpha positional sums.
