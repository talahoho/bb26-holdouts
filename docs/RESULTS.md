# Results on the 389,503 list

## Totals (2026-12-10)

| Class | Machines |
|---|---|
| Halts | 322 |
| Non-halting (checked certificate) | 23,890 |
| Undecided | 365,291 |

None of the proofs is a Lean proof: "proved" means a separately coded Python checker accepted the certificate.

## Where each result came from

| Source | New | Cost | Files |
|---|---|---|---|
| Halter hunts: hashlife (sessions 1-2) | 148 halters | | `sweeps/halter_sweeps/reports/01_*` |
| Halter hunts: Cascade screen + hashlife | 123 halters | about 9 core-h | `sweeps/halter_sweeps/reports/02_*` |
| Halter hunts: fresh hashlife parameters | 42 halters | about 10 core-h | `sweeps/halter_sweeps/reports/03_*` |
| Single-machine halt hunts (run machine by machine) | 9 halters | | `data/halters.txt` |
| FAR (Python + Glucose), stages S1-S5b | 10,281 proofs | 534 core-h | `sweeps/nonhalting_far/` |
| farx d6, d7 | 7,563 proofs | 87 core-h | `sweeps/farx_sweep/` |
| Rule-set induction | 4,089 proofs | 19 core-h | `sweeps/ruleset_sweep/` |
| farx d8 mirrored | 1,956 proofs | 52 core-h | `sweeps/farx2_sweep/` |
| Single-machine block-DFA proof (line 299316) | 1 proof | | `data/certificates/` |

The 9 single-machine halters were re-run when added to the list: all reproduce their step counts (8 with `hl2`, one, 14,824,162,199,562,910 steps, with `acck`). The block-DFA certificate is re-checked by `tests/run.py`.

## Data files (`data/`)

| File | Contents |
|---|---|
| `holdouts_389503.txt.gz` | the list (read-only input) |
| `halters.txt` | machine_id, machine_code, steps |
| `nonhalting_proved_{far,farx,ruleset,farx2,other}.tsv` | machine_id, machine_code, stage, checker |
| `undecided_current.txt.gz` | machine_id, machine_code (generated) |
| `machine_status_389503.tsv.gz` | status, detail, hashlife reach, deepest FAR stage (generated) |
| `growth_class_389503.tsv.gz` | tape-width class of every machine |
| `certificates/` | FAR certificates of the S1-S5b stages and the block-DFA certificate |

Certificates of the other sweeps are in `sweeps/*/results/*/certs.jsonl.gz`.

## Caveats

* Halters above about 5e10 steps from the whole-list hunts rest on hashlife only (no plain or Cascade confirmation).
* Halting steps exclude the halting transition.
* "Undecided" says nothing about a machine.
