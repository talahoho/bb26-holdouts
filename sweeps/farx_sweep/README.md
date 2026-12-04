# farx sweep: FAR with a single start state, over the 378,909 undecided machines (2026-12-04 onwards)

Input: every machine still UNDECIDED after the earlier sweeps (389,503 list - 313 halters - 10,281 FAR proofs).
Snapshot: `input_status.tsv.gz`. **Only proofs made by this sweep are counted**; pilot proofs are not carried over.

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

Chosen: **d6 on everything, then d7 on the survivors, 10,000 conflicts each**: about 2.8% of the pilot sample, estimated 40-45 h
wall on 2 cores. Adding d8 would take about 30 h more for about 0.4% more (under half the proofs per hour), so it was left out.
Order: reach 1e10-1e14 first (highest yield), then 1e9-1e10, then the rest, shuffled within each band.

## Running, resuming, reporting

    pip install python-sat      # only needed for the older tools/deciders/far.py, not for farx
    ./build.sh                  # clones Kissat (pinned commit), builds bin/farx
    python3 sweep.py run --workers 2     # resumable: finished chunks (500 machines) are never repeated
    python3 sweep.py status
    python3 report.py           # works on a partial run: publishes the lists and REPORT.txt

While a session is running the sweep, progress is committed to the **`farx-sweep` branch** about every 20 minutes. To resume after an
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
