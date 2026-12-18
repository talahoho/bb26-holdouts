# Instructions for sessions working in this repo

* Read `docs/LESSONS.md` before choosing an experiment, `docs/AVENUES.md` for what to try, `docs/TOOLS.md` for what exists.
* Machine id = 1-based line number in `data/holdouts_389503.txt.gz`. Copy machine strings by script, never type them.
* A run without a halt proves nothing: say "undecided". **Proved** only if a certificate is accepted by its independent checker (`tools/deciders/checkers.py`); external or unverified provers give claims only. A halter found by one engine family should be confirmed by another or by plain simulation.
* Sweeps: one decider setting over every undecided machine, resumable chunks, one commit per finished sweep (no checkpoint commits). Put it in `sweeps/<name>/` with a README saying setting, input, yield, cost.
* After adding results: append to `data/halters.txt` or add `data/nonhalting_proved_<sweep>.tsv`, run `python3 tools/build_status.py`, update `README.md` and `docs/RESULTS.md`.
* **After any sweep that finds halters** also run `python3 tools/multi_undefined_halters.py check`. A halter whose machine has two or more `---` cells needs a row (halt cell = the `---` transition it halted at, and the sweep that found it) in `data/halters_multi_undefined.tsv`; `... add --sweep <folder> --detail <where>` fills it in and rewrites `docs/MULTI_UNDEFINED_HALTERS.md`. `tests/run.py` fails while one is missing. Also update the count in that page's summary line in `docs/RESULTS.md`.
* A new decider needs a plug-in entry with positive and negative controls and checker corruption tests (`tools/deciders/README.md`).
* Cyclers, translated cyclers and run-aways over blank tape are detected and certified inside `tools/cyc.c`, `tools/hl2.cpp` and `bmm` (`docs/TOOLS.md`, certificates checked by `tools/cycler_check.py`). Do not write further deciders for them. The 2026-12-11 bmm sweep could only detect run-aways (4 machines, late ones); it did not look for in-place or translated cycles, so no whole-list sweep has yet measured how many of those the list holds.
* Before finishing, run `python3 tests/run.py` (in the background: it takes over 10 minutes).
