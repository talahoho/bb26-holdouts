# bdfa2 sweep: block-DFA ladder with crossing counters, side parities and a head register (2026-12-27/28)

**Result: 36,871 non-halting proofs** (11.33%) on 325,311 undecided machines (the survivors of the bdfa sweep), 4.6 core-h on 2 cores, about 8,000 proofs per core-hour.
All 36,871 certificates accepted by `tools/deciders/blockdfa_reg_check.py`.

## Setting
One setting for every machine: `ladder.txt`, 70 lines tried in order, first proof wins. No time limits, so the run is deterministic.
Each line is `key=value` settings. As in the bdfa sweep, every written block carries a **tag**, and automata built over (block, tag) symbols are checked for closure.

| Keys | Meaning | Read by the checker |
|---|---|---|
| `b`, `mir` | block size, mirror image | yes |
| `wd` | the tag keeps the last `wd` writer macro states | yes |
| `ev`, `vc`, `vm`, `em`, `rm` | visit counter: which visits count (`ev`; 6 = leaving rightwards, 7 = head crossed the block, reset when it bounced back; 16 = 8-bit event masks `em`/`rm`), exact up to `vc`, then mod `vm` | yes |
| `ue`, `um` | second counter with its own event | yes |
| `ex` | extra tag component (old first cell, register, turn history) | yes |
| `keep` | a block step that changes nothing keeps the tag | yes |
| `rg` | small register carried by the head | yes |
| `Ln Lm La Lz Rn Rm Ra Rz` | run-length history per side: count cap, modulus, runs kept at head / far end | no (search only) |
| `pm pmw wv wt` | weighted length of each side modulo `pm` | no |
| `bag bs` | extra history state: 5 = parity of the number of each symbol on that side of the head; `bs` limits it to one side | no |
| `S T` | caps on automaton states and tuples | no |

The keys the checker does not read only choose which automata are generated; closure is checked directly on the edge tables, so they cannot affect soundness.

## What made the difference (proofs whose winning rung uses it)
* Block size 1: 36,303 of 36,871.
* Side parities (`bag`, mostly 5): 32,793.
* Counting crossings or one direction only (`ev` 6 or 7): 26,638.
* `keep`: 23,464. Head register: 13,930. Second counter: 9,056.

## Yield
| Ladder prefix | 1 | 2 | 3 | 10 | 20 | 40 | 70 |
|---|---|---|---|---|---|---|---|
| Proofs | 8,740 | 13,941 | 15,228 | 25,254 | 30,146 | 33,420 | 36,871 |

Rung 0 alone (about 0.1 ms per machine) proves 2.7% of the survivors. By growth class: log 32,445 of 109,553 (29.6%), sqrt 4,219 of 160,586 (2.6%), cbrt 207 of 55,172 (0.4%).
Automaton states: median 271, 90% under 1,120, largest at the 10,000 cap.

## Run, resume, verify
```
g++ -O3 -march=native -std=c++17 -o bdfa2 bdfa2.cpp
python3 sweep.py run          # skips finished chunks; re-run after any interruption
python3 sweep.py status
python3 sweep.py collect      # results/proofs.tsv
python3 verify.py ladder.txt results/proofs.tsv.gz /tmp/verified.tsv      # about 10 minutes on 2 cores
```
`results/manifest.json` holds the hashes of ladder, engine and frozen input. Chunk files and the frozen input are not committed.

## Checks done
* 36,871 of 36,871 certificates re-derived and accepted (`results/verified.tsv.gz`).
* The full ladder on all 8,290 known halters: 0 proofs.
* The cleaned engine gives output identical to the development engine on 3,000 machines; two chunks re-run after the sweep matched exactly.
* `tests/bdfa2_test.py` (a sweep proof for every feature value the ladder uses, halter and corruption controls), plug-in `bdfa2` in the decider contract test.

## How the ladder was designed (`design/`, records of the pilot scripts; they expect pilot files that are not committed)
1. Screens of one new feature at a time, grafted on the 32 first old rungs, 4,000 survivors. Ordinary parameter changes: 4 proofs. Visit counting only on crossings: 147. Only on writer change: 106. Parity history: 81.
2. Random-mutation search over combinations, about 7,400 settings on those 4,000, levelling off near 470 (11.75%).
3. Candidates (494) measured on 8,000 fresh machines, ordered greedily by new proofs per second: 11.7% with 80 rungs.
4. On 4,000 machines never used for design: 10 rungs 8.1%, 30 rungs 10.0%, 70 rungs 11.3%, 80 rungs 11.5%. Sweep: 11.33%.
Cut at 70: rungs 71-80 would have cost about 5.8 more core-h for about 0.2%.

Tried and not used: a start offset in the first block, coarsening of deep history items, set-style "symbols seen" history (little), compression of repeating words in the history (1-2 new machines in 4,000 per setting).
One engine bug was found in development: tags outgrowing the symbol lookup key merged distinct symbols and "proved" 94% of the pilot. The fixed engine compares both fields; the independent checker is what protects the results.
