# Results on the 389,503 list

## Totals (2027-01-01)

**Working-list rule: only results of whole-list sweeps are counted.**

| Class | Machines |
|---|---|
| Halts | 8,438 |
| Non-halting (checked certificate) | 111,237 |
| Undecided | 269,828 |

None of the proofs is a Lean proof: "proved" means a separately coded Python checker accepted the certificate.

## Reduction by sweep (oldest first)

| Finished | Sweep | New halts | New proofs | Undecided after |
|---|---|---:|---:|---:|
| | Starting list | | | 389,503 |
| before 11-22 | halter hunts (hashlife, Cascade) | 313 | | 389,190 |
| 12-04 | FAR | | 10,281 | 378,909 |
| 12-07 | farx d6, d7 | | 7,563 | 371,346 |
| 12-09 | rule-set induction | | 4,089 | 367,257 |
| 12-10 | farx d8 mirrored | | 1,956 | 365,301 |
| 12-11 | bmm (4 run-aways certified 12-12) | 1,925 | 4 | 363,372 |
| 12-15 | hlw (halters confirmed by 12-17) | 2,477 | 148 | 360,747 |
| 12-21 | cascr | 525 | | 360,222 |
| 12-24 | bmmc | 3,050 | 34 | 357,138 |
| 12-26 | bdfa | | 31,827 | 325,311 |
| 12-28 | bdfa2 | | 36,871 | 288,440 |
| 12-29 | bdfa3 | | 7,578 | 280,862 |
| 12-29 | bdfa4 | | 6,481 | 274,381 |
| 12-30 | bdfa5 | | 1,899 | 272,482 |
| 12-31 | bdfa6 | | 1,440 | 271,042 |
| 01-01 (2027) | ind | 148 | 1,066 | 269,828 |
| | **Total** | **8,438** | **111,237** | **269,828** |

Dates are 2026 unless marked. The cascr input had 360,745 machines: 299234 and 299316 were left out and were decided later (bmmc, bdfa).

## Where each result came from (oldest first)

| Source | New | Cost | Files |
|---|---|---|---|
| Halter hunts: hashlife (sessions 1-2) | 148 halters | | `sweeps/halter_sweeps/reports/01_*` |
| Halter hunts: Cascade screen + hashlife | 123 halters | about 9 core-h | `sweeps/halter_sweeps/reports/02_*` |
| Halter hunts: fresh hashlife parameters | 42 halters | about 10 core-h | `sweeps/halter_sweeps/reports/03_*` |
| FAR (Python + Glucose), stages S1-S5b | 10,281 proofs | 534 core-h | `sweeps/nonhalting_far/` |
| farx d6, d7 | 7,563 proofs | 87 core-h | `sweeps/farx_sweep/` |
| Rule-set induction | 4,089 proofs | 19 core-h | `sweeps/ruleset_sweep/` |
| farx d8 mirrored | 1,956 proofs | 52 core-h | `sweeps/farx2_sweep/` |
| bmm block-macro halting sweep (24-cell blocks, 17M macro steps) | 1,925 halters | 6.6 core-h | `sweeps/bmm_sweep/` |
| Run-away over blank tape (machines 149809, 161372, 211174, 286035: seen by bmm, certified later by plain simulation / hashlife / `cycler_check.py` replay) | 4 proofs | seconds | `data/runaway_certificates.tsv`, `data/nonhalting_proved_runaway.tsv` |
| hlw hashlife sweep (one setting, 363,372 machines): halters confirmed by plain simulation (`fast.c`, `fast2.c`), bmm, acck or Cascade | 2,477 halters; the last 70 confirmed by `cascr` (Cascade + chain rule, fixed radius, small table) | 121 core-h + about 40 core-h of confirmation | `sweeps/hlw_sweep/`, `data/halters.txt` |
| hlw sweep: translated-cycle certificates (window), accepted by `cycler_check.py` | 148 proofs (156 found) | | `data/nonhalting_proved_hlw.tsv` |
| cascr sweep (Cascade window memo, fixed radius 8, 1 s per machine, 360,745 machines): 525 halted, all confirmed by plain simulation (`fast2`, 501), acck (11), Cascade windows (6) or bmm (7, tuned per machine) | 525 halters (518 by plain/acck/Cascade, the 7 longest by bmm) | about 100 core-h | `sweeps/cascr_sweep/`, `data/halters.txt` |
| bmmc sweep (block-macro + symbolic excursion memo, b=8, 4e8 macro steps, prune at 2^20; 360,222 machines, 17 core-h): halters confirmed by the memo-free replay and a second engine (acck 2,944, fast2, hl2, `bmx` 104); cycles accepted by `cycler_check.py` with exact reachability from `bmx` | 3,050 halters (up to 2.2e16 steps, includes 299234) and 34 non-halting proofs (33 translated windows, 1 run-away) | 17 core-h sweep, about 20 core-h verification | `sweeps/bmmc_sweep/`, `data/nonhalting_proved_bmmc.tsv`, `data/bmmc_cycle_certificates.tsv`, `data/bmmc_halter_confirmation.tsv`, `data/halters_multi_undefined.tsv` |
| bdfa sweep (tagged block-DFA ladder, 48 settings, 357,138 machines), includes 299316 | 31,827 proofs | 7.9 core-h | `sweeps/bdfa_sweep/`, `data/nonhalting_proved_bdfa.tsv` |
| bdfa2 sweep (block-DFA ladder with crossing counters, side parities and a head register, 70 settings, 325,311 machines) | 36,871 proofs | 4.6 core-h | `sweeps/bdfa2_sweep/`, `data/nonhalting_proved_bdfa2.tsv` |
| bdfa3 sweep (block-DFA ladder whose tags store a head register: whole-tape parities and counters, 60 settings, 288,440 machines) | 7,578 proofs | 2.4 core-h | `sweeps/bdfa3_sweep/`, `data/nonhalting_proved_bdfa3.tsv` |
| bdfa4 sweep (one-sided pushdown closure: tagged DFA on one side, exact saturated stack on the other, 36 settings, 280,862 machines) | 6,481 proofs | 4.3 core-h | `sweeps/bdfa4_sweep/`, `data/nonhalting_proved_bdfa4.tsv` |
| bdfa5 sweep (bdfa4 with an exact window in the history, new setting search, 80 settings, 274,381 machines) | 1,899 proofs | 10.6 core-h | `sweeps/bdfa5_sweep/`, `data/nonhalting_proved_bdfa5.tsv` |
| bdfa6 sweep (bdfa5 closure with a late start, block phase and state folding, 45 settings, 272,482 machines) | 1,440 proofs | 7.6 core-h | `sweeps/bdfa6_sweep/`, `data/nonhalting_proved_bdfa6.tsv` |
| ind (rules and round map) | 148 halters, 1,066 proofs | 9.2 core-h | `sweeps/ind_sweep/` |

The bmm halters were each re-run by a second engine (`hl2` unbounded hashlife, or for 50 `acck`), and by plain C when under 4e9 steps (252 of them): same exact step count every time, see `sweeps/bmm_sweep/results/confirmed.tsv`.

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
| `nonhalting_proved_bdfa2.tsv` | the 36,871 bdfa2 proofs; `stage` `bdfa2-rN` = setting N (0-based) of `sweeps/bdfa2_sweep/ladder.txt` |
| `nonhalting_proved_bdfa3.tsv` | the 7,578 bdfa3 proofs; `stage` `bdfa3-rN` = setting N (0-based) of `sweeps/bdfa3_sweep/ladder.txt` |
| `nonhalting_proved_bdfa4.tsv` | the 6,481 bdfa4 proofs; `stage` `bdfa4-rN` = setting N (0-based) of `sweeps/bdfa4_sweep/ladder.txt` |
| `nonhalting_proved_bdfa5.tsv` | the 1,899 bdfa5 proofs; `stage` `bdfa5-rN` = setting N (0-based) of `sweeps/bdfa5_sweep/ladder.txt` |
| `nonhalting_proved_bdfa6.tsv` | the 1,440 bdfa6 proofs; `stage` `bdfa6-rN` = setting N (0-based) of `sweeps/bdfa6_sweep/ladder.txt` |
| `nonhalting_proved_ind.tsv` | the 1,066 ind proofs; `stage` `ind-closed-map` or `ind-infinite-rule` |
| `halters_certified.tsv` | 146 halters with a checked certificate and no exact step count (halting cell, rounds, size of the final exponent) |

Certificates of the other sweeps are in `sweeps/*/results/*/certs.jsonl.gz`.

## Caveats

* All 2,472 new hlw halters are now confirmed by an independent engine (plain simulation, bmm, acck, Cascade or `cascr`); `data/halters_claims_hlw.tsv` is empty. 8 hlw non-halting certificates need replays above 2.5e11 steps and are also not counted.
* Halters above about 5e10 steps from the earlier whole-list hunts rest on hashlife only. The bmm halters above 4e9 steps rest on two engines (bmm plus `hl2` or `acck`), not plain simulation.
* Halting steps exclude the halting transition.
* "Undecided" says nothing about a machine.
* The 146 certified halters of the ind sweep rest on one method (search and separately coded checker); no second engine reached them.
* The run-away proofs are replay proofs (`tools/cycler_check.py` re-simulates the machine for the certificate's step count with its own kernel and checks the blank tape beyond the head and the blank chain); they are not Python-checker certificates of `tools/deciders/checkers.py`, so `tests/run.py` does not re-run them in its data tests.
