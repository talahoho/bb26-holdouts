# Results on the 389,503 list

## Totals (2026-12-16)

| Class | Machines |
|---|---|
| Halts | 4,716 |
| Non-halting (checked certificate) | 24,042 |
| Undecided | 360,745 |

None of the proofs is a Lean proof: "proved" means a separately coded Python checker accepted the certificate.

## Where each result came from

| Source | New | Cost | Files |
|---|---|---|---|
| Halter hunts: hashlife (sessions 1-2) | 148 halters | | `sweeps/halter_sweeps/reports/01_*` |
| Halter hunts: Cascade screen + hashlife | 123 halters | about 9 core-h | `sweeps/halter_sweeps/reports/02_*` |
| Halter hunts: fresh hashlife parameters | 42 halters | about 10 core-h | `sweeps/halter_sweeps/reports/03_*` |
| Single-machine halt hunts (run machine by machine) | 9 halters | | `data/halters.txt` |
| bmm block-macro halting sweep (24-cell blocks, 17M macro steps) | 1,922 halters (1,925 found; 3 were already known) | 6.6 core-h | `sweeps/bmm_sweep/` |
| FAR (Python + Glucose), stages S1-S5b | 10,281 proofs | 534 core-h | `sweeps/nonhalting_far/` |
| farx d6, d7 | 7,563 proofs | 87 core-h | `sweeps/farx_sweep/` |
| Rule-set induction | 4,089 proofs | 19 core-h | `sweeps/ruleset_sweep/` |
| farx d8 mirrored | 1,956 proofs | 52 core-h | `sweeps/farx2_sweep/` |
| Run-away over blank tape (machines 149809, 161372, 211174, 286035: seen by bmm, certified later by plain simulation / hashlife / `cycler_check.py` replay) | 4 proofs | seconds | `data/runaway_certificates.tsv`, `data/nonhalting_proved_runaway.tsv` |
| Single-machine block-DFA proof (line 299316) | 1 proof | | `data/certificates/` |
| hlw hashlife sweep (one setting, 363,372 machines): halters confirmed by plain simulation (`fast.c`, `fast2.c`), bmm, acck or Cascade | 2,472 halters (all new halts found); the last 70 confirmed by `cascr` (Cascade + chain rule, fixed radius, small table) | 121 core-h + about 40 core-h of confirmation | `sweeps/hlw_sweep/`, `data/halters.txt` |
| hlw sweep: translated-cycle certificates (window), accepted by `cycler_check.py` | 148 proofs (156 found) | | `data/nonhalting_proved_hlw.tsv` |

The 9 single-machine halters were re-run when added to the list: all reproduce their step counts (8 with `hl2`, one, 14,824,162,199,562,910 steps, with `acck`). The block-DFA certificate is re-checked by `tests/run.py`.

The bmm halters were each re-run by a second engine (`hl2` unbounded hashlife, or for 50 `acck`), and by plain C when under 4e9 steps (252 of them): same exact step count every time, see `sweeps/bmm_sweep/results/confirmed.tsv`. Of the 10 machines that earlier single-machine work had decided, the sweep re-found 3 (299163, 299241, 299356); 299156, 299166, 299234, 299245, 299307, 299319 (halters) and 299316 (a block-DFA proof) remain results of single-machine work only (table in `sweeps/bmm_sweep/README.md`).

## Data files (`data/`)

| File | Contents |
|---|---|
| `holdouts_389503.txt.gz` | the list (read-only input) |
| `halters.txt` | machine_id, machine_code, steps |
| `halters_multi_undefined.tsv` | the halters with two or more `---` cells: machine, steps, undefined cells, halting cell, finding sweep, how the cell was checked (page: `docs/MULTI_UNDEFINED_HALTERS.md`) |
| `halters_claims_hlw.tsv` | hlw halters not counted (second engine hl3 or none) |
| `nonhalting_proved_{far,farx,ruleset,farx2,other,runaway,hlw}.tsv` | machine_id, machine_code, stage, checker |
| `runaway_certificates.tsv` | the four run-away certificates (JSON, for `tools/cycler_check.py`), step counts found by hl2, bmm and plain simulation |
| `undecided_current.txt.gz` | machine_id, machine_code (generated) |
| `machine_status_389503.tsv.gz` | status, detail, hashlife reach, deepest FAR stage (generated) |
| `growth_class_389503.tsv.gz` | tape-width class of every machine |
| `certificates/` | FAR certificates of the S1-S5b stages and the block-DFA certificate |

Certificates of the other sweeps are in `sweeps/*/results/*/certs.jsonl.gz`.

## Halters with several undefined transitions

48 of the 4,716 halters have two or more `---` cells (47 with two, 298877 with three); each halts at one of them. Full list, with the halting cell and the sweep that found each: `docs/MULTI_UNDEFINED_HALTERS.md` (data: `data/halters_multi_undefined.tsv`). Found by: bmm sweep 17, hlw sweep 30, single-machine work 1 (299234); none from the earlier hashlife hunts. After every sweep that finds halters run `python3 tools/multi_undefined_halters.py check` and add new rows with `add`.

## Caveats

* All 2,472 new hlw halters are now confirmed by an independent engine (plain simulation, bmm, acck, Cascade or `cascr`); `data/halters_claims_hlw.tsv` is empty. 8 hlw non-halting certificates need replays above 2.5e11 steps and are also not counted. 8 hlw non-halting certificates need replays above 2.5e11 steps and are also not counted. 299156, 299166, 299245, 299307 and 299319 were re-found by the sweep at their known step counts.
* Halters above about 5e10 steps from the earlier whole-list hunts rest on hashlife only. The bmm halters above 4e9 steps rest on two engines (bmm plus `hl2` or `acck`), not plain simulation.
* Halting steps exclude the halting transition.
* "Undecided" says nothing about a machine.
* The run-away proofs are replay proofs (`tools/cycler_check.py` re-simulates the machine for the certificate's step count with its own kernel and checks the blank tape beyond the head and the blank chain); they are not Python-checker certificates of `tools/deciders/checkers.py`, so `tests/run.py` does not re-run them in its data tests.
