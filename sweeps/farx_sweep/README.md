# farx sweep: FAR with a single start state, over the 378,909 undecided machines (2026-12-04 to 2026-12-07)

Input: every machine still UNDECIDED after the earlier sweeps (389,503 list - 313 halters - 10,281 FAR proofs).
Snapshot: `input_status.tsv.gz`. **Only proofs made by this sweep are counted**; pilot proofs are not carried over.

## Result (complete)

**7,563 new non-halting proofs, 0 rejected.** 371,346 machines remain undecided (389,503 - 313 halters - 10,281 earlier FAR - 7,563).

| pass | machines run | proved | yield | core-hours |
|---|---|---|---|---|
| d6, 10,000 conflicts | 378,909 | 4,689 | 1.24% | 39.6 |
| d7, 10,000 conflicts (on d6 survivors) | 374,220 | 2,874 | 0.77% | 47.6 |
| total | | 7,563 | 2.0% of 378,909 | 87.2 (about 44 h wall, 2 cores) |

Yield by earlier hashlife reach (log10 steps), proved / run: d6 / d7 - reach under 8: 1245/127129, 751/125884; 8-9: 798/132301, 518/131503;
9-10: 987/100385, 650/99398; 10-11: 737/10446, 504/9709; 11-12: 829/6876, 407/6047; 12-14: 93/1434, 44/1341; 14 and over: 0/338, 0/338.
No NO_AUTOMATON (UNSAT) results were returned at these sizes; the rest hit the conflict limit.

Checks after the run: all 7,563 certificates re-verified from scratch with `far_check.py` (0 bad); ids and code strings match
`data/holdouts_389503.txt.gz`; no overlap with the 10,281 earlier proofs; no overlap with the 313 halters; 300 randomly chosen proved machines
simulated 2e7 steps each without halting. The pilot estimate of about 10,000 was too high, mostly because the 900-machine pilot happened to show 1.5% in the largest group (reach under 9) where the full run gave 0.4-1.0%.
The run was interrupted by two sandbox restarts (about 00:51 on 5 Dec and 06:07 on 5 Dec); finished blocks were kept and nothing was redone.

Note on "decided": a proof is a certificate accepted by `far_check.py`. None of these is a Lean proof and none is registered under `machines/*/result.json`.

## The tool: `src/farx.cpp` (new)

Same proof system as `tools/deciders/far.py` (separate left/right Boolean NFAs, one-step closure, checked by
`tools/deciders/far_check.py`, which shares no code with it), with these differences:

| change | effect measured in the pilots |
|---|---|
| `a0=1`: each automaton has exactly one start state (alpha = beta = e0) | the key change. d5 / 30k conflicts on 40 earlier d5 proofs: Kissat 22 -> 39, CaDiCaL 14 -> 33 |
| C++ encoder + Kissat 4.0.4 instead of Python + Glucose4 | removes Python overhead; Kissat beat CaDiCaL |
| `k.stable=2 k.simplify=0` (stable search only, no inprocessing) | d7 / 10k on 300 machines: 9 -> 9 proofs, 0.69 -> 0.49 s per machine |
| profile-guided build (`build.sh`) | about 10% faster, identical results |

Tried and not used: lex-leader symmetry breaking (`sym=1`, fewer proofs), deterministic side (`ldet`, `rdet`), no re-entry to the
start state (`nore`), one-symbol-per-state (`homog`), shared OR auxiliaries (`z`), mirrored search, other seeds.
Solver and encoder choices were made on small samples (single-digit proof counts), so treat differences below about 2x as noise.

A restricted search cannot make a proof unsound: each certificate is an ordinary FAR certificate (d states).

## Choosing the sweep (900 random undecided machines, 2 cores; raw rows in `pilots/pilot_results.tsv`)

| setting (all `a0=1 sym=0 k.stable=2 k.simplify=0`) | proved / 900 | s per machine |
|---|---|---|
| d7, 5,000 conflicts | 4 | 0.26 |
| d6, 10,000 | 15 | 0.43 |
| d7, 10,000 | 18 | 0.49 |
| d8, 10,000 | 17 | 0.60 |
| d7, 20,000 | 21 | 1.01 |
| **d6 10k then d7 10k (union)** | **25** | about 0.92 |
| d6 + d7 + d8 (union) | 29 | about 1.5 |

Chosen: **d6 on everything, then d7 on the survivors, 10,000 conflicts each**: 2.8% of the pilot sample (the full sweep got 2.0%), estimated 40-45 h
wall on 2 cores (actual: about 44 h). Adding d8 would take about 30 h more for about 0.4% more (under half the proofs per hour), so it was left out.
Order: reach 1e10-1e14 first (highest yield), then 1e9-1e10, then the rest, shuffled within each band.

## Running, resuming, reporting

    pip install python-sat      # only needed for the older tools/deciders/far.py, not for farx
    ./build.sh                  # clones Kissat (pinned commit), builds bin/farx
    python3 sweep.py run --workers 2     # resumable: finished chunks (500 machines) are never repeated
    python3 sweep.py status
    python3 report.py           # works on a partial run: publishes the lists and REPORT.txt

The sweep is complete. If it ever needs repeating or extending, progress was committed to the `farx-sweep` branch while it ran. To resume after an
interruption: check out that branch, `./build.sh`, `python3 sweep.py run`. Results are bounded by conflicts, not time, so they reproduce.

| path | contents |
|---|---|
| `results/<pass>/cNNNN.json` | per-chunk counts, CPU time, settings, ids with NO_AUTOMATON, rejected ids |
| `results/<pass>/cNNNN.certs.jsonl.gz` | accepted certificates |
| `REPORT.txt` | totals and yield by reach (generated) |
| `../data/nonhalting_proved_farx.tsv` | machines proved by this sweep (generated) |
| `../data/undecided_current.txt.gz` | machines still undecided (generated) |
| `../data/machine_status_389503.tsv.gz` | full status table (regenerated) |

Caveats: Proved means a certificate accepted by `far_check.py`; nothing here is a Lean proof, and nothing is registered in `machines/*/result.json`.
A machine without a proof is undecided, nothing more.
