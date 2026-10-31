# Instructions for sessions working in this repo

* Read `PROCESS.md` first. Machine ids: `500000 + k` is line `k + 1` of `list/holdouts_500000_500500.txt`.
* To start a machine: `python3 tools/triage.py <id>`. It copies the string from the list and runs the pipeline. Never type a machine string.
* Read `machines/<id>/auto/profile.md`, not raw logs.
* A run without a halt proves nothing. Status labels are defined in `README.md`.
* Do not spend effort on cyclers and translated cyclers; they do not occur in these holdouts.
* Stage 2: `python3 tools/decide.py <id> [--tier standard]` (or `triage.py <id> --decide`). Only results from `tools/deciders/certcheck.py` are Proved; Ligocki's results are Claimed. Do not use the bbchallenge-deciders Python RepWL/FAR/NGramCPS: they are 2-symbol only. `MIGRATION.md` lists what is missing.
* Before finishing, run `python3 tests/run.py`.
