# Instructions for sessions working in this repo

* Read `docs/LESSONS.md` before choosing an experiment, `docs/AVENUES.md` for what to try, `docs/TOOLS.md` for what exists.
* Machine id = 1-based line number in `data/holdouts_389503.txt.gz`. Copy machine strings by script, never type them.
* A run without a halt proves nothing: say "undecided". **Proved** only if a certificate is accepted by its independent checker (`tools/deciders/checkers.py`); external or unverified provers give claims only. A halter found by one engine family should be confirmed by another or by plain simulation.
* Sweeps: one decider setting over every undecided machine, resumable chunks, one commit per finished sweep (no checkpoint commits). Put it in `sweeps/<name>/` with a README saying setting, input, yield, cost.
* After adding results: append to `data/halters.txt` or add `data/nonhalting_proved_<sweep>.tsv`, run `python3 tools/build_status.py`, update `README.md` and `docs/RESULTS.md`.
* A new decider needs a plug-in entry with positive and negative controls and checker corruption tests (`tools/deciders/README.md`).
* Do not spend effort on cyclers and translated cyclers; they do not occur in these holdouts.
* Before finishing, run `python3 tests/run.py` (in the background: it takes over 10 minutes).
