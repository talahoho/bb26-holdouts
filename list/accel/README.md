# list/accel: accelerator run data (stages 2o/2p)
Raw rows are gzipped (`*.jsonl.gz`, one JSON object per line; `zcat k2_r0.jsonl.gz | head`).
`tools/accel_analyze_k*.py` read the `.gz` directly; to resume a run with `accel_run_k2.py`, `gunzip -k` the stage file first.
* `k2_compact.tsv`: one row per machine, all rounds. r0 = 19 configs in order `2/0 4/0 6/0 8/0 12/0 16/0 20/0 4/2 8/4 12/6 16/8 -5/0 -6/0 -8/0 -10/0 -5/7 -6/19 -8/101 -10/401` (b/phase); cell codes: log10 reach, `T` too long, `M` table full, `E` error, `H<n>` halted at n steps. r1..r3 cells: `b/ph:value:fitdeg:jumps:verified[:secs]`.
* `run_k_compact.tsv`: stage 2o run, 15 configs plus finals.
* `k2_summary.tsv`, `run_k_summary.tsv`: per-machine best result.
