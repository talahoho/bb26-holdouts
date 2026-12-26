# Results on the 389,503 list

## Totals (2026-12-26)

**Working-list rule: only results of whole-list sweeps are counted.** Single-machine results are kept in `data/single_machine/` and are not in these totals; it now holds none (299234 moved out on 2026-12-24, 299316 on 2026-12-26).

| Class | Machines |
|---|---|
| Halts | 8,290 |
| Non-halting (checked certificate) | 55,902 |
| Undecided | 325,311 |

None of the proofs is a Lean proof: "proved" means a separately coded Python checker accepted the certificate.

## Where each result came from

| Source | New | Cost | Files |
|---|---|---|---|
| Halter hunts: hashlife (sessions 1-2) | 148 halters | | `sweeps/halter_sweeps/reports/01_*` |
| Halter hunts: Cascade screen + hashlife | 123 halters | about 9 core-h | `sweeps/halter_sweeps/reports/02_*` |
| Halter hunts: fresh hashlife parameters | 42 halters | about 10 core-h | `sweeps/halter_sweeps/reports/03_*` |
| Single-machine halt hunts (run machine by machine) | none counted (the 8 that sweeps re-found are counted under bmm and hlw; 299234 is now a bmmc-sweep result) | | `data/single_machine/` |
| bmm block-macro halting sweep (24-cell blocks, 17M macro steps) | 1,922 halters (1,925 found; 3 were already known) | 6.6 core-h | `sweeps/bmm_sweep/` |
| FAR (Python + Glucose), stages S1-S5b | 10,281 proofs | 534 core-h | `sweeps/nonhalting_far/` |
| farx d6, d7 | 7,563 proofs | 87 core-h | `sweeps/farx_sweep/` |
| Rule-set induction | 4,089 proofs | 19 core-h | `sweeps/ruleset_sweep/` |
| farx d8 mirrored | 1,956 proofs | 52 core-h | `sweeps/farx2_sweep/` |
| Run-away over blank tape (machines 149809, 161372, 211174, 286035: seen by bmm, certified later by plain simulation / hashlife / `cycler_check.py` replay) | 4 proofs | seconds | `data/runaway_certificates.tsv`, `data/nonhalting_proved_runaway.tsv` |
| bdfa sweep (tagged block-DFA ladder, 48 settings, 357,138 machines), includes 299316 | 31,827 proofs | 7.9 core-h | `sweeps/bdfa_sweep/`, `data/nonhalting_proved_bdfa.tsv` |
| hlw hashlife sweep (one setting, 363,372 machines): halters confirmed by plain simulation (`fast.c`, `fast2.c`), bmm, acck or Cascade | 2,472 halters (all new halts found); the last 70 confirmed by `cascr` (Cascade + chain rule, fixed radius, small table) | 121 core-h + about 40 core-h of confirmation | `sweeps/hlw_sweep/`, `data/halters.txt` |
| hlw sweep: translated-cycle certificates (window), accepted by `cycler_check.py` | 148 proofs (156 found) | | `data/nonhalting_proved_hlw.tsv` |
| cascr sweep (Cascade window memo, fixed radius 8, 1 s per machine, 360,745 machines): 525 halted, all confirmed by plain simulation (`fast2`, 501), acck (11), Cascade windows (6) or bmm (7, tuned per machine) | 525 halters (518 by plain/acck/Cascade, the 7 longest by bmm) | about 100 core-h | `sweeps/cascr_sweep/`, `data/halters.txt` |
| bmmc sweep (block-macro + symbolic excursion memo, b=8, 4e8 macro steps, prune at 2^20; 360,222 machines, 17 core-h): halters confirmed by the memo-free replay and a second engine (acck 2,944, fast2, hl2, `bmx` 104); cycles accepted by `cycler_check.py` with exact reachability from `bmx` | 3,050 halters (up to 2.2e16 steps, includes 299234) and 34 non-halting proofs (33 translated windows, 1 run-away) | 17 core-h sweep, about 20 core-h verification | `sweeps/bmmc_sweep/`, `data/nonhalting_proved_bmmc.tsv`, `data/bmmc_cycle_certificates.tsv`, `data/bmmc_halter_confirmation.tsv`, `data/halters_multi_undefined.tsv` |

The 9 halters found earlier by single-machine work were re-run: all reproduce their step counts (8 with `hl2`, one, 14,824,162,199,562,910 steps, with `acck`). Eight of them were re-found by the bmm and hlw sweeps and count as results of those sweeps; the ninth (299234) is not counted. The 299316 certificates are re-checked by `tests/run.py`.

The bmm halters were each re-run by a second engine (`hl2` unbounded hashlife, or for 50 `acck`), and by plain C when under 4e9 steps (252 of them): same exact step count every time, see `sweeps/bmm_sweep/results/confirmed.tsv`. Of the 10 machines that earlier single-machine work had decided, the sweep re-found 3 (299163, 299241, 299356); 299156, 299166, 299245, 299307 and 299319 were re-found by the hlw sweep. 299234 (bmmc sweep) and 299316 (bdfa sweep) have since been decided by whole-list sweeps, so no result rests on single-machine work only.

## Halters with two or more undefined transitions

93 halters have two or more `---` cells and halt at one of them. All are in `data/halters_multi_undefined.tsv` (bmm sweep 17, hlw sweep 30, cascr sweep 3, bmmc sweep 43, including 299234). Sweep folders may keep their own extract in `results/`; `data/` holds only the central file.

## Data files (`data/`)

| File | Contents |
|---|---|
| `holdouts_389503.txt.gz` | the list (read-only input) |
| `halters.txt` | machine_id, machine_code, steps |
| `halters_claims_hlw.tsv` | hlw halters not counted (second engine hl3 or none) |
| `nonhalting_proved_{far,farx,ruleset,farx2,runaway,hlw}.tsv` | machine_id, machine_code, stage, checker |
| `nonhalting_proved_bmmc.tsv`, `bmmc_cycle_certificates.tsv` | the 34 bmmc-sweep proofs (33 translated windows, 1 run-away) and their certificates (JSON for `tools/cycler_check.py --reach-bmx`) |
| `bmmc_halter_confirmation.tsv` | for each of the 3,050 bmmc halters: memo-free replay and the second engine that reproduced the exact step count |
| `halters_multi_undefined.tsv` | the one central list of all halters with two or more undefined (`---`) cells: halting cell, finding sweep, how the cell was checked |
| `runaway_certificates.tsv` | the four run-away certificates (JSON, for `tools/cycler_check.py`), step counts found by hl2, bmm and plain simulation |
| `undecided_current.txt.gz` | machine_id, machine_code (generated) |
| `machine_status_389503.tsv.gz` | status, detail, hashlife reach, deepest FAR stage (generated) |
| `growth_class_389503.tsv.gz` | tape-width class of every machine |
| `certificates/` | FAR certificates of the S1-S5b stages |
| `nonhalting_proved_bdfa.tsv` | the 31,827 bdfa proofs; `stage` `bdfa-rN` = setting N (0-based) of `sweeps/bdfa_sweep/ladder.txt` |
| `single_machine/` | results of single-machine work that no whole-list sweep has confirmed (currently none); not counted, not read by `build_status.py` |

Certificates of the other sweeps are in `sweeps/*/results/*/certs.jsonl.gz`.

## Caveats

* All 2,472 new hlw halters are now confirmed by an independent engine (plain simulation, bmm, acck, Cascade or `cascr`); `data/halters_claims_hlw.tsv` is empty. 8 hlw non-halting certificates need replays above 2.5e11 steps and are also not counted. 8 hlw non-halting certificates need replays above 2.5e11 steps and are also not counted. 299156, 299166, 299245, 299307 and 299319 were re-found by the sweep at their known step counts.
* Halters above about 5e10 steps from the earlier whole-list hunts rest on hashlife only. The bmm halters above 4e9 steps rest on two engines (bmm plus `hl2` or `acck`), not plain simulation.
* Halting steps exclude the halting transition.
* "Undecided" says nothing about a machine.
* The run-away proofs are replay proofs (`tools/cycler_check.py` re-simulates the machine for the certificate's step count with its own kernel and checks the blank tape beyond the head and the blank chain); they are not Python-checker certificates of `tools/deciders/checkers.py`, so `tests/run.py` does not re-run them in its data tests.
