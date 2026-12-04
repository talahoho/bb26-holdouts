# What was not migrated from the project, and why

The project (`claude/` folder) stays as the archive. The repo carries every result, the proofs, the checks that back stated facts, and the tools; it does not carry duplicates, opinion-based grading, generated pages, or sources that no longer exist.

| Project item | Decision | Reason / where the useful part went |
|---|---|---|
| `build.py` (DATA + hand-scored S/G/I/D/F/R/C grades, leaderboard), `LEADERBOARD.md`, `ZOO` cards | **dropped** | The grades were stated to be opinion ("my opinion vectors"), not a result, and the formula adds no information. The factual fields of every DATA entry (status, behaviour, laws, open questions, max steps, Lean/axioms) are in `machines/<id>/result.json` and `NOTES.md` |
| `tools/gen_master.py`, `master_tpl.html`, `MASTER_INDEX.html/.md`, `machines_master.json` | **dropped** | Generated from `build.py`; replaced by `RESULTS.md` generated from the records by `tools/registry.py` (no template to keep in sync, no hand-maintained META table) |
| `tools/selfcheck.py`, `MANIFEST.sha256`, `sim.py` | **dropped** | Superseded by `tests/run.py` and `tm.run_ref` (see `MIGRATION.md` section 1) |
| `tools/fast.c`, `tools/ngramcps.py`, `tools/std_taxonomy.py`, `data/std_classes.json` | migrated in stage 2 | already in the repo (`tools/legacy/ngramcps_v0.py` for the legacy tool) |
| `machines/BB26_*.lean.md` (500009, 011, 012, 013, 014, 015, 019, 020) | **migrated verbatim** | `machines/<id>/proof/`, compiled with Lean 4.15.0, delta checked against the list |
| `machines/BB26_500000/04/05/06/07/08/10 ...` Lean files | **not available** | never stored in the project (only in the old repository); the records say `lean-missing` |
| `machines/FINDINGS_*.md` | condensed | `NOTES.md` per machine (facts, numbers, what is not done); the original text remains in the project |
| `machines/SCRIPTS_*.md` | partly migrated | only scripts that back a stated fact are in `machines/<id>/scripts/` with a recorded run; exploratory one-offs, Lean-file generators (replaced by `tools/leancheck.py`) and duplicates of repo tools were left out. Not migrated: scripts for 500016-500017 beyond the ones listed in their records, 500022's fit script (inline analysis, no script was stored) |
| `README.md`, `PROJECT.md` | condensed | per-machine sections became `NOTES.md`; the workflow is `PROCESS.md` / `CLAUDE.md`; recipes are in `docs/RECIPES.md` |
| `AUDIT.md` | condensed | `docs/HISTORY.md` (errors found and what each proof was validated with) |
| `ZOOLOGY_REVIEW.md` | **not migrated** | community-taxonomy reading notes. Its machine mapping is in `data/std_classes.json` (already in the repo). Not re-read in this pass; if the wiki class definitions are needed they should be re-fetched from the wiki (the old notes also list what could not be retrieved) |
| `reference/INDUCTIVE_ACCELERATOR.md`, `reference/FASTSIM_10S_RESULTS.md` | **dropped** | describe tools whose sources were lost; the benchmarks cannot be reproduced |
| `bb27/*` (children of 500013) | **dropped** | a separate line of work, stated as not part of this workflow |
| Root-level `build.py`, `build 2.py`, `LEADERBOARD.md`, `AUDIT.md`, `README 2.md`, `PROJECT.md`, `GITHUB_MIGRATION.md` (project) | duplicates / stale | the old notes call the root copies stale duplicates of the `claude/` files. Not deleted from the project: that is the owner's call |
| `2x6_holdouts_500000_500500.txt` | already in the repo | `list/holdouts_500000_500500.txt` (two independent transcriptions, `list/CHECKSUM`) |
