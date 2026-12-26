# bdfa sweep: tagged block-DFA closure ladder (2026-12-25/26)

**Result: 31,827 non-halting proofs** (8.91%) on 357,138 undecided machines, 7.9 core-h on 2 cores. All certificates accepted by `tools/deciders/blockdfa_tag_check.py`.
Includes 299316, until now a single-machine result (setting 11 of the ladder, 104 automaton states; the old certificate had 1,364).

## Setting
One setting for every machine: `ladder.txt`, 48 (block-DFA generator, caps) lines tried in order, first proof wins. No time limits, so the run is deterministic.
Line format: `b,mnc,mod,len1,len2, mncR,modR,len1R,len2R, pm, tag, max_states, max_tuples, mirror`.
The idea that matters: every written block carries a **tag** (which states last wrote it, how often it has been written modulo m, ...). The automata are built
over tagged blocks, so parity and history information that a plain run-length history forgets is kept. Proofs by tag mode: 31 (two writers + visits mod 3)
15,553; 32 (mod 4) 6,288; 81 2,719; 61 1,454; 6 1,211.

## Yield
| Ladder prefix | 1 | 2 | 3 | 10 | 24 | 48 |
|---|---|---|---|---|---|---|
| Proofs | 13,772 | 18,327 | 19,615 | 26,305 | 28,662 | 31,827 |

By growth class: log 29,673 of 139,226 (21.3%), sqrt 2,087 of 162,673 (1.3%), cbrt 67 of 55,239 (0.1%). Automaton states: median 505, 90% under 1,343, max 9,155.

## Run, resume, verify
```
g++ -O3 -march=native -std=c++17 -o bdfa bdfa.cpp
python3 sweep.py run          # skips finished chunks; re-run after any interruption
python3 sweep.py status
python3 sweep.py collect      # results/proofs.tsv
python3 verify.py ladder.txt results/proofs.tsv.gz /tmp/verified.tsv
```
`results/manifest.json` holds the hashes of ladder, engine and frozen input (the undecided list before this sweep). Chunk files are not committed.

## Checks done
* 31,827 of 31,827 certificates re-derived and accepted (`results/verified.tsv.gz`); untagged unmirrored ones also by the older `blockdfa_check.py`.
* The full ladder on all 8,290 known halters: 0 proofs.
* Kill-and-resume tested on 4,000 machines. `tests/bdfa_test.py`.

## How the ladder was designed (`design/`)
1. Random settings on samples: plain and asymmetric histories gave almost nothing (about 0.1%); writer tags gave 2.9%.
2. Evolutionary search over 2,000 settings (4,000 machines), then a second round with richer tags on 6,000 machines the first ladder missed.
3. Greedy ordering by new proofs per second on a fresh 7,000-machine sample. Settings ranked after 48 added nothing on a 600-machine benchmark and were cut.
Sample estimate 9.3%, sweep 8.9%.

299316 was the target that motivated the sweep, but no setting was added for it: the old rung proved unnecessary.
