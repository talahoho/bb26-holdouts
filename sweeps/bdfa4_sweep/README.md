# bdfa4 sweep: one-sided pushdown closure over tagged blocks (2026-12-29)

**Result: 6,481 non-halting proofs** (2.31%) on 280,862 undecided machines (the survivors of the bdfa3 sweep), 4.3 core-h, 2 h 9 min wall on 2 cores
(about 1,500 proofs per core-hour, 3,000 per wall hour). All 6,481 certificates accepted by `tools/deciders/blockdfa_pds_check.py`.

## The method
bdfa, bdfa2 and bdfa3 abstract **both** sides of the tape by history-generated DFAs over (block, tag) symbols. bdfa4 abstracts only **one** side that way.
The other side, head block included, is kept **exactly** as a pushdown stack, and the set of reachable stacks is computed by post* saturation into an NFA.
The decorations (tags, head register) and the history rules of the DFA are those of bdfa3.

For the same left DFA and tags, the exact right side is at least as strong as any right-side DFA, so the right-side history keys disappear.
It is in the family of FAR (a DFA on one side, a saturated NFA on the other), but over decorated block symbols and with a generated, not searched, DFA.

Certificate (`blockdfa_pds`): symbol table, DFA edges, NFA nodes (control nodes are `[macro state, register, DFA state]`) and NFA transitions.
The checker recomputes the decoration from the rung string and tests closure of every control-node transition. It shares no code with the engine.

## Setting
One setting for every machine: `ladder.txt`, 36 lines tried in order, first proof wins. No time limits, so the run is deterministic.
`S` and `T` cap DFA states and NFA transitions. Other keys are the bdfa3 keys (`sweeps/bdfa3_sweep/README.md`); `mir=1` mirrors the machine, which swaps
which side is abstracted.

## Yield
| Ladder prefix | 1 | 2 | 3 | 5 | 10 | 15 | 20 | 25 | 30 | 36 |
|---|---|---|---|---|---|---|---|---|---|---|
| Proofs | 2,144 | 3,105 | 3,855 | 4,432 | 5,394 | 5,711 | 6,007 | 6,155 | 6,291 | 6,481 |

By growth class: log 3,509 of 71,884 (4.88%), sqrt 2,770 of 154,145 (1.80%), cbrt 202 of 54,833 (0.37%).
DFA states: median 444, 90% under 1,630, max 3,000. NFA transitions: median 4,122, 90% under 20,828, max 59,959.
Wins by block size: 1: 1,390, 2: 3,517, 3: 1,142, 4 and more: 432. Mirrored settings won 172.

## What matters
* 6,393 wins are on settings that store the register in the tag (`ex`), 6,185 use side parities (`bag`), only 133 a whole-tape sum (`gf`).
* **Caps.** 3,125 proofs come from rungs with `T=8000`. In pilots, raising `T` from 60,000 to 200,000 cost about 5 times as much for about 9% more proofs.
* **Which side.** In a random screen, settings with `mir=0` averaged many times more proofs than `mir=1`: the machines of this list have a preferred orientation.

## Run, resume, verify
```
g++ -O3 -march=native -std=c++17 -o bdfa4 bdfa4.cpp
python3 sweep.py run          # skips finished chunks
python3 sweep.py status
python3 sweep.py collect      # results/proofs.tsv
python3 verify.py ladder.txt results/proofs.tsv.gz /tmp/verified.tsv
```
`results/manifest.json` holds the hashes of ladder, engine and frozen input. Chunk files and the frozen input are not committed.

## Checks done
* 6,481 of 6,481 certificates re-derived and accepted (`results/verified.tsv.gz`). The first pass rejected 679 because the checker lacked head register
  rule `rg=9`, which the setting search had used. The rule was added to `blockdfa_mem_check.py` (shared decoration code) and only those were re-checked.
* The full ladder on all 8,290 known halters before the sweep: 0 proofs.
* A separate review agent tried to make the checker accept a halting machine (perturbed and hand-built certificates, before `rg=9` was added): none accepted.
* `tests/bdfa4_test.py`, plug-in `bdfa4` in the decider contract test.

## How the ladder was designed (`design/`: records of pilot scripts; they expect pilot files that are not committed, and older engine variants)
1. 4,000 bdfa3 survivors: 349 random settings (93 union), then mutation search on 12,000 survivors (about 200 settings, over 300 union).
2. The best settings re-measured at smaller caps, then a greedy choice by new proofs per second.
3. 8,000 machines not used in design: 2.44% (the sweep: 2.31%).

Tried with no gain: counterexample-guided refinement of the histories, per-symbol count precision, history windows longer than 8.
