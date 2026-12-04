# Process

The pipeline goes from cheap to expensive. Each stage writes small JSON files to `machines/<id>/auto/`; the next stage reads them. Results are cached by machine string, tool version and budget, so nothing runs twice. A person or an AI session reads the summary, not the raw output.

## Stages

| # | Stage | What it does | Status |
|---|---|---|---|
| 0 | Intake and verification | Copies the string from the list, validates it, builds a behavioural canonical form, extracts static structure, checks for duplicates | **implemented** |
| 1 | Simulation profile | Runs a fast simulator with a budget; records tape extent, edge-extension events, snapshots, transition usage; cross-checks two other simulators; fits growth class and exact edge-time laws | **implemented** |
| 2 | Deciders with certificates | **Implemented (first part):** n-gram CPS with history and a separately coded certificate checker (`tools/decide.py`, `tools/deciders/`), Ligocki's CPS and CTL1-4 as unverified claims. **Also implemented:** RepWL, block CPS, FAR / generalised FAR and a bouncer decider (the last proves none of the list). **Also implemented:** MITM-WFAR (`wfar.py`; proves no new list machine). **Also implemented:** RepWL in the literature form (`repwl3.py`; proves 500010) and the block-DFA closure of mxdys' RWL_mod (`blockdfa.py`; proves 34 further list machines) and RepWL with modular exponents (`repwlmod.py`; proves none of the list). **Also implemented (stage 2j):** CTL with block sets (`ctl.py`; proves none of the list), block CPS with per-block history (`bcps_h.py`; 13 new list machines) and the FAR d = 5 / 150k-conflict tier (5 new). **Not yet:** Enumerate.py, a certificate for external claims (see `MIGRATION.md`). Cyclers and translated cyclers are skipped: they do not occur in these holdouts | **partly implemented** |
| 3 | Behaviour extraction | Periodic structure, macro-rule inference with exponent parameters, counter detection, classification against the standard classes; every rule validated on fresh configurations with exact step counts | planned |
| 4 | Family templates | Per class: required rules, what to validate, a generated Lean skeleton that imports a shared library and takes its transition table from `m.txt` | planned |
| 5 | Verdict | Automatic status never goes above Empirical/Bounded; only a built Lean proof or a verified certificate gives Proved | planned |

## What stage 0 and stage 1 may claim

Stage 0 claims only facts about the string: it is well-formed and matches the list line, which transitions halt, what the canonical form is, whether another machine in the list has the same canonical form.

Stage 1 claims only facts about the run:

* **Halted** at an exact step count, confirmed by an independent C simulator. A halt within 2e6 steps is also confirmed by the Python reference simulator.
* **No halt within the budget.** Never "non-halting".
* **Growth class** from the width exponent. It is a description of the run so far.
* **Edge-time law**: an exact quasi-polynomial or linear recurrence that holds on all recorded events past a transient. It is "Empirical" until proved, and the number of events that support it is reported. A recurrence fitted on very few events (for example 12) is flagged weak.
* **Cross-checks**: the fast profiling simulator (`tools/prof.c`) is compared with the Python reference simulator at steps 1e4, 1e5 and 1e6 (state, head, extent, non-zero count and a hash of the whole tape) and with the independent C simulator `tools/fast.c` at the end of the run. A disagreement stops the pipeline.

## What stage 2 may claim

* **Proved** only if a certificate produced by our own search is accepted by `tools/deciders/certcheck.py` (separate code, small, tested against corrupted certificates). The label is only as strong as that checker; it is Python written by the same author as the search, not a Lean proof.
* **Claimed (external, unverified)** for success reported by Ligocki's CPS / CTL. Never Proved.
* **Undecided** when the ladder runs out. It says nothing about the machine.
* If stage 1 recorded a halt, any non-halting claim raises `SOUNDNESS ALERT` and is not reported.
* Results are cached per attempt in `.cache/stage2/` (key: string, decider, parameters, code versions).

## Routing hints from stage 1

| Observation | Suggests |
|---|---|
| Width ~ log t | Counter. Word-level macro map plus block-lift rounds (500020, 500019 as templates) |
| Width ~ t^(1/3), exact polynomial edge law | Cubic bell. Sweep lemmas and a round lemma in Lean (500014, 500015 as templates) |
| Width ~ sqrt t | Bouncer, or bouncer plus counter. Run RepWL, FAR, NGramCPS with history first; the bouncer decider (`--tier bouncer`) proves none of the list so far |
| Compact tape, doubling then overflow | Shift-overflow counter |
| One edge frozen | Look at the active window, not at the extension times |
| A rare transition that fires only about log t times | A carry or a gate: build the nearest halting words off-orbit and find the invariant that excludes them |

## Records

Every machine that has results has `machines/<id>/result.json` (schema `docs/RESULT_SCHEMA.md`). `python3 tools/registry.py validate` ties each label to its evidence (Lean file whose `delta` equals the list string, or a certificate re-checked by `certcheck`); `python3 tools/registry.py build` regenerates `RESULTS.md`. Stage 2 results enter the record through `registry.sync` (called by `decide.py` and `triage.py --decide`): a verified certificate sets status Proved / basis certificate and logs the change; external claims and undecided ladders are recorded without changing the status.

## Adding a decider

A decider is a plug-in (`tools/deciders/plugins.py`). It is accepted only with cheap controls, enforced by `tests/deciders_contract.py` (part of `tests/run.py`): a positive control, a negative control (a halting machine must never be proved), and for proof deciders a checker that accepts the certificate, rejects at least two corruptions and rejects the certificate for another machine. Details in `tools/deciders/README.md`.

## Completion of one machine

A machine is done when all of these are true. Where something is missing, say exactly which item.

1. `machines/<id>/m.txt` is copied from the list and `tools/triage.py <id>` passes.
2. `machines/<id>/result.json` and `NOTES.md` hold the status label from the README table, key numbers, and what was not done; `python3 tools/registry.py validate` passes and `RESULTS.md` is rebuilt.
3. Any proof is a real `.lean` file that builds with the pinned toolchain; `native_decide` uses are listed as bounded checks.
4. Tests pass, including a regression run on the earlier machines.

## Machines with known results (used by the regression tests)

500001 (left edge law), 500012 (Pell recurrence), 500013 (halts), 500014 and 500015 (cubic bells with exact laws), 500018 (frozen left edge), 500020 (log width), 500021 (cube-root width), 500022 (sqrt width).
