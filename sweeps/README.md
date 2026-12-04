# sweeps/ — whole-list sweeps over the 389,503-machine 2x6 holdout list

Self-contained section collecting every sweep run on the **live 389,503-machine holdout list**: the three halter hunts
(hashlife / Cascade / fresh-parameter) and the non-halting FAR sweep. Built so more stages, deciders and results can be added.

**Machine id here = 1-based line number in `data/holdouts_389503.txt.gz`.** This is *not* the repo's `500000+k` numbering
(that one indexes `list/holdouts_500000_500500.txt`). Machines are identified by their code string, which is unambiguous.

## Status (as of 2026-12-04)

| Class | Machines | Basis |
|---|---|---|
| Halts (empirical) | 313 | found by hashlife/Cascade sweeps; step counts in `data/halters_313.txt` |
| Non-halting, FAR-proved | 10,281 (2.64% of non-halters) | FAR certificate accepted by `tools/deciders/far_check.py`; 0 rejected; certificates in `data/far_certificates.zip` |
| Undecided | 378,909 | every one was run at FAR d5 / 100,000 conflicts and none of the sweeps resolved it |

Per-machine table: `data/machine_status_389503.tsv.gz` (`machine_id, machine_code, status, detail, reach_log10, deepest_far_stage`).
`reach_log10` = log10 of steps reached in the earlier hashlife sweep (blank if never recorded). FAR success peaks for reach 1e10–1e14.

## Layout

| Path | Contents |
|---|---|
| `data/` | the list, 313 halters, 10,281 proved machines (+ `far_certificates.zip`), per-machine status table |
| `build_status.py` | rebuilds the status table after you add halters / proofs |
| `halter_sweeps/` | hashlife, Cascade and fresh-parameter halter sweeps: sources (`src/`), `build.sh`, resumable driver `sweep.py` (stages S1–S5), original session drivers, stage input lists (`inputs/`), pilots, three reports (`reports/`), results xlsx |
| `nonhalting_far/` | FAR sweep: `nsweep.py` (resumable chunked driver), `stages.json` (stage parameters), `verify_certs.py`, `run_queue.sh`, `backup_loop.sh`, analysis/report scripts, parameter experiments (`exp/`, `pilots/`), reports and journals (`reports/`) |

Reports to read first: `nonhalting_far/reports/nonhalting_sweep_report.txt` (full non-halting write-up),
`halter_sweeps/reports/01..03_*.txt` (halter sweeps, 148 → 271 → 313 halters).

## Caveats (important)

* **Halters are empirical.** They come from simulation (hashlife engines, partly cross-checked with plain simulators). They have **not** been compared with the repo's own `machines/*/result.json` records or registry, and no Lean/Proved label is implied.
* **FAR proofs are not yet in the repo registry.** Each certificate passes the repo's independent checker, but nothing here writes `machines/<id>/result.json`. Registering them (with the 500000+k mapping) is a follow-up.
* A run without a halt proves nothing; "Undecided" means undecided, not non-halting.
* Sweeps used the FAR decider with `shared=False, det=False`; conflict budget is deterministic, so results reproduce.
* Cost so far: ~534 core-hours for the FAR sweep.

## Reproducing / extending

> **Dependency:** the FAR scripts import `tools/deciders/far.py` and `far_check.py`, which live on the `decider-expansion` branch and are not yet on `main`. Merge that branch (or set `FAR_DIR`) before running them. The halter sweeps and all data are standalone.


Non-halting FAR sweep (uses `tools/deciders/far.py` and `far_check.py` from this repo; needs `python-sat`):
```
cd sweeps/nonhalting_far
export NS_RUN=$PWD/nrun                       # state dir (git-ignored)
python3 nsweep.py init S5b && python3 nsweep.py run S5b --workers 2   # resumable: re-run after any interruption
python3 verify_certs.py nrun/S5b              # re-check every certificate with far_check
python3 final_report.py                       # regenerate the report from nrun/
./run_queue.sh                                # the S5 -> S5b -> S3b queue used for the final stages
```
Add a stage by adding an entry to `stages.json` (`d`, `conflicts`, `chunk`, `input` = previous stage or `all`, or `input_file`).
Env: `FAR_DIR` (decider dir), `NS_LIST` (alternative machine list).

Halter sweeps:
```
cd sweeps/halter_sweeps && ./build.sh         # needs g++/gcc, unsigned __int128
python3 sweep.py list                          # stage presets
python3 sweep.py run S5 --workers 4            # fresh-parameter sweep (~36,000 core-s)
python3 sweep.py halters                       # aggregate -> run/halters.tsv, flags NEW vs the known 313
```
Smoke tests (both pass): a 60-machine FAR stage with all certificates accepted by `far_check`, and `sweep.py` re-finding a known halter.

After adding results: update `data/halters_313.txt` / `data/nonhalting_proved_10281.tsv`, then `python3 build_status.py`.
Ideas for further work: stronger FAR parameters on the 1e10–1e14 reach pocket, other deciders (RepWL, block CPS; see `tools/deciders/`),
registering FAR proofs in `machines/*/result.json`, Lean/independent verification of the 313 halters.
