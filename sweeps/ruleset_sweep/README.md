# Sweep 1: rule-set induction over the whole undecided list (2026-12-08 to 2026-12-09)

Decider: `tools/deciders/ruleset.py` (bouncer-style family S(n) inferred from the trajectory, nested loops as lemmas, induction on n), certificates accepted by
`tools/deciders/ruleset_check.py` (independent code). It had only been run on the 501-machine list before. Setting: budget 300,000 steps, **1 s cap per machine**, both orientations.
Input: all 371,346 machines undecided after the farx sweep (every machine, no class filter). Driver `sweep.py` (resumable, 500-machine chunks, fixed shuffled order), aggregation `report.py`.

## Result: 4,089 new non-halting proofs, 0 rejected; 367,257 machines remain undecided

18.8 core-hours (0.18 s per machine, 217 proofs per core-hour; about 10 h wall on 2 cores, run in pieces because the sandbox restarted several times). Every certificate re-checked by `report.py`;
300 randomly chosen proved machines simulated 2e7 steps without halting.

| tape-growth class (width at 1e6 steps; `../data/growth_class_389503.tsv.gz`) | machines | proved | yield | s per machine |
|---|---|---|---|---|
| cbrt (width ~ t^(1/3)) | 59,665 | 4,087 | 6.85% | 0.17 |
| sqrt (width ~ t^(1/2)) | 169,483 | 2 | 0.001% | 0.06 |
| log (width ~ log t) | 142,198 | 0 | 0 | 0.33 |

Why the 1 s cap: in a 1,400-machine pilot with a 20 s cap, 95% of proofs finished in 0.13 s and 99% within 1 s; the cap cut mean cost from 2.2 s to 0.2 s per machine and lost 1-2% of proofs.
The decider only proves machines whose left-edge tapes show a stable periodic-run shape with affine exponents; odometer-style tapes (several nested counters with carries) give no candidate.

Files: `results/rs1/certs.jsonl.gz` (id, code, certificate), `results/rs1/outcomes.tsv.gz` (every machine: result, seconds, candidates tried), `REPORT.txt`, proof list `../data/nonhalting_proved_ruleset.tsv`.
Resume / rerun: `../run_queue.sh` (per-chunk jsonl files are kept locally under `results/rs1/`, git-ignored; `report.py` consolidates them).
Relaxed front-end settings (window 4, min copies 2, period 16, more strides, 3M-step budget) were tried on 591 survivors: 0-1 further proofs each, not worth a sweep.
