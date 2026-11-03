# Instructions for sessions working in this repo

* Read `PROCESS.md` first. Machine ids: `500000 + k` is line `k + 1` of `list/holdouts_500000_500500.txt`.
* To start a machine: `python3 tools/triage.py <id>`. It copies the string from the list and runs the pipeline. Never type a machine string.
* Read `machines/<id>/auto/profile.md`, not raw logs.
* A run without a halt proves nothing. Status labels are defined in `README.md`.
* Do not spend effort on cyclers and translated cyclers; they do not occur in these holdouts.
* Stage 2: `python3 tools/decide.py <id> [--tier standard]` (or `triage.py <id> --decide`). Only certificates accepted by their independent checker (`tools/deciders/checkers.py` dispatches to certcheck / block_cps_check / repwl_check / far_check) are Proved; Ligocki's results are Claimed. Do not use the bbchallenge-deciders Python RepWL/FAR/NGramCPS: they are 2-symbol only. `MIGRATION.md` lists what is missing.
* Results live in `machines/<id>/result.json` (schema `docs/RESULT_SCHEMA.md`); `RESULTS.md` is generated: never edit it, run `python3 tools/registry.py build`. A label must match its evidence: `python3 tools/registry.py validate`. A Lean proof counts only after `lean` compiled it here and `tools/leancheck.py` matched its `delta` to the list string. Machines marked `lean-missing` are claims we cannot reproduce.
* A new decider needs a plug-in entry in `tools/deciders/plugins.py` with self-tests (positive and negative controls, corruption tests for the checker); see `tools/deciders/README.md`. `python3 tests/deciders_contract.py` must pass.
* Lean 4.15.0 (core only) is not preinstalled; recipes and the toolchain note are in `docs/RECIPES.md`.
* Before finishing, run `python3 tests/run.py`.
