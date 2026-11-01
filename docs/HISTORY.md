# Verification history carried over from the project audit

Only items that bear on how far a result can be trusted. Dates are those of the old notes.

## Errors found and corrected
* **500012, 2026-10-15.** The first pass used a hand-typed string with `1RA` instead of `1RB` in one transition (state B reading 4). It produced a clean but irrelevant proof for a different machine; withdrawn. Consequence: strings are only ever copied from the list by script, and `tools/leancheck.py` now checks that a Lean `delta` equals the machine string.
* **Registration skipped repeatedly** (500016-18, 500021, 500022): the old per-machine checklist was not carried out until the user asked. Consequence here: a record (`result.json`) is validated by `tests/run.py`, `RESULTS.md` must be current, and `decide.py` updates the record itself.
* **Lost accelerators** (`hl.py` hashlife, `macro.py` period-2 macro machine, `indacc.py`, `fastsim.c`): described in the old notes, never stored. Results that used them (500006 9.6e11 steps, 500008 6.9e11, 500010 8.2e11, 500009 1.4e10) are historical; only plain C (`tools/fast.c`, about 2e8 steps/s) is reproducible here.

## Evidence behind the five complete proofs (500009, 500014, 500015, 500019, 500020)
* Lean 4.15.0 core only, no sorry, no native_decide; axioms propext, Quot.sound (500014's `X_reached` also uses Classical.choice via `omega`). All five compile in this repo (2026-11-01).
* **Model fidelity (old notes):** the Lean `runN` was compared with plain C (state, scanned symbol, non-zero count) at several step counts: 500014 at 1000, 12345, 1e5, 1e6; 500015 at 1000, 12345, 1e5, 1e6, 5e6; 500019 at five counts; 500020 at 17, 1000, 1e5, 1e6. Not re-run here; the repo instead checks the `delta` table against the list string.
* **Mutation tests (old notes):** changing one transition of `delta` breaks compilation (500014: `B5->4R` to `3R`, `A1->3RB` to `3RA`; 500015: `A4->5RB` to `5LB`, `B3->3RB` to `3RA`; 500019: `A4->5RB`, `B3->4RB`; 500020: `A5->0RB`, `B4->5LB`, `A4->4RB`). Not re-run here.
* **Statement validation before proving (old notes):** lemma statements were checked on a list model (`lemmas_check.py`, `rule_check.py`, `wordcheck.py`, `wrapcheck.py`, `tmcheck.py`); those scripts are in `machines/<id>/scripts/` where migrated.

## 500013 (halts)
Hashlife reached the halt after 15/15 boundary exits matched plain simulation (to 1.38e9); `fast.c`, `snap.c`, `indep.c` agree on 3,398,524,063 steps, head 34,783, 41,897 non-zero cells, span -213..51,443; a natively compiled run of the Lean model (8.5 min) agrees. In this repo `tests/run.py --slow` re-derives the halt with the stage-1 simulators.

## 500000
Proved in Lean according to the old notes (`not_halts`, exact timed version; ns(1..4) = 10, 179, 43872, 2863355413). The Lean files were in the original repository, not in the project: **not reproducible here**.

## Open verification items from the old audit
Full in-kernel `native_decide` run for 500013 (about 1 hour); proofs of Rule1/Rule2 for all parameters (500011, 500012); block rules for 500004, 500005, 500010; Lean proofs of the exact time laws of 500019 and 500020 (optional).
