# Migration ledger (backward reasoning D4 added 2026-11-07; RepWL-mod added 2026-11-06; block-DFA / RWL_mod added 2026-11-06; RepWL v3 added 2026-11-05; WFAR / MITM-WFAR added 2026-11-04; stage 2b added 2026-11-03; stage 3 text 2026-11-01; stage 2 text 2026-10-31, unchanged except where marked)

## Stage 2h (2026-11-07): D4 backward reasoning

Done: `tools/deciders/backward.py`, `backward_check.py`, plug-in `Backward`, tier `backward` (radius 1..6), catalogue set `backward` (radius 1..7), tests `tests/backward_test.py` (7 checks) + 27 contract checks; details, tests and the measured depth analysis in `docs/DECIDERS.md` ("Backward reasoning"). Result: **no list machine** (0 of 501, radius 1..7; 135 hit the cap at 7). On 3,000 random 2x6 machines with 1-2 halting cells it proves about 9.5% and never a machine that halts. A forward n-gram filter (reduced product) was prototyped and removed no abstract path to the start, so it was not kept. Written new, not wrapped: Ligocki's `Backtracking_Filter.py` was not run (no network route to the pinned commit was tried), so there is no comparison with it. Not done: exact-depth unfolding as in the BB(5) decider (halting-witness mode), backward reasoning over the block macro machine, a product with the block-DFA abstraction.

## Stage 2g (2026-11-06): RepWL with modular exponents (my original reading of RWL_mod)

Done: `tools/deciders/repwlmod.py`, `repwlmod_check.py`, tier `repwlmod`, catalogue set `repwlmod`, tests `tests/repwlmod_test.py`; details in `docs/DECIDERS.md`. Result: **no list machine** (0 of 501; 0 of the 6 open sqrt-width machines on a wider grid). With m = 1 it equals `repwl3`; with m > 1 it proves random machines that plain RepWL does not. Kept in the pipeline as an independent, cheap rung and as a negative result: modular counts on an exact word list do not help where the half-tape shapes proliferate (compare `blockdfa`).

## Stage 2f (2026-11-06): block-DFA closure, mxdys' RWL_mod ("FAR RWL_mod" of the Stage 3 tables)

Done: `tools/deciders/blockdfa.py`, `blockdfa_check.py`, tier `blockdfa`, catalogue set `blockdfa`, tests `tests/blockdfa_test.py`, data `tests/data/mxdys_rwlmod_sample.txt` (MIT); details in `docs/DECIDERS.md` ("Block-DFA closure"). Source: busycoq BB6 branch, `verify/CTL.v` (found by cloning; the wiki page names no source). Result: **34 new list machines proved** (41 in all with 7 re-proofs), among them the sqrt-width holdout 500006; 56 of 501 now have certificates. This is the "RepWL within FAR" idea of the previous entry: it is not RepWL inside FAR, it is a different decider (generated run-length-history automata) that bbchallenge counts as a FAR variant. Not done: the `simT` pre-simulation and the one-automaton FAR form of the Coq code; 500016 and 500022 undecided; a per-rung catalogue sweep.

## Stage 2e (2026-11-05): D3 RepWL in the literature form

Done: `tools/deciders/repwl3.py`, `repwl3_check.py`, tier `repwl3`, catalogue sets `repwl3` / `repwl3big`, tests `tests/repwl3_test.py`; details in `docs/DECIDERS.md` ("RepWL in the literature form"). Result: **500010 proved** (b = 111, T = 2/3; b = 222, T = 2), 22 of 501 list machines now certificate-proved. The small grid proves none; 500006, 500016, 500022 resist 32 block sizes. The "RepWL within FAR" hybrid turned out to be mxdys' RWL_mod: see stage 2f.

## Stage 2d (2026-11-04): MITM-WFAR

Done: **D2 for MITM-WFAR**: `tools/deciders/wfar.py`, `wfar_search.c`, `wfar_check.py`, tier `wfar`, tests `tests/wfar_test.py`; details, tests and results in `docs/DECIDERS.md` ("MITM-WFAR"). Result on the list: **no new machine** (500177, 500228, 500395 are re-proved, but they were FAR machines and the WFAR certificates have all weights 0); n = 16 on the four sqrt-width machines found nothing. 14 of the 17 community certificates' machines are re-proved by our search; 3 need deeper-memory runs not matched yet. A separate non-MITM "WFAR" has no available definition and was not built. The bouncer decider was published unchanged with explicit ability notices (0 of 501).

Stage 2k (2026-11-10, rule-set decider) raised it to 112 of 501; stage 2j (2026-11-09) had raised the count to 74 of 501 (CTL, block CPS with history, FAR d = 5; `docs/DECIDERS.md`). Still open from this list: D1 (stronger bouncer engine), D4-D7 (D3 done, see stage 2e), the 20-record follow-ups (classification, community-list check), larger WFAR searches (n >= 16, three unreproduced community machines, weights other than +-1).

## Stage 2b: RepWL, block CPS, FAR and generalised FAR

**Reading of the request.** "RWL, CPS, FAR and generalised FAR": RepWL; CPS (n-gram CPS with history existed, so the new CPS is block / macro-cell CPS, gap G5); FAR (one automaton for the whole tape); generalised FAR = separate left/right automata and nondeterminism. True weighted FAR (integer weights, non-regular) was **not** built: see the list below.

| Item | Where | Evidence |
|---|---|---|
| RepWL over the block macro machine (cells or blocks), certificate + checker | `tools/deciders/repwl.py`, `repwl_check.py` | contract tests, `tests/stage2b.py` (normal-form agreement, random corpus) |
| Block n-gram CPS, semi-naive search, certificate + checker | `block_cps.py`, `block_cps_check.py` | agrees with n-gram CPS at b = 1 on 240 runs |
| FAR / generalised FAR, SAT search (python-sat), Boolean-matrix certificate + finite-inequality checker | `far.py`, `far_check.py` | weight semantics tested on simulated runs and random configurations |
| Macro machine: search side and separate checker-side reference | `macro.py`, `macro_ref.py` | compared on 1,920 random steps |
| Checker dispatch, tiers (`quick` extended, `standard`, `deep`, `far`, `block`), capability sweep | `checkers.py`, `decide.py`, `catalogue.py`, `docs/DECIDERS.md`, `list/catalogue_*.tsv` | whole list swept: 24,048 rung attempts + 501 deep |
| **Result: 20 more list machines proved** (500000, 500001, 500038, 500084, 500138, 500145, 500177, 500195, 500207, 500228, 500250, 500281, 500329, 500382, 500390, 500395, 500421, 500436, 500443, 500461) | `machines/<id>/` | certificates re-checked; `registry.py validate`: 45 records, 0 errors |

500000 was previously "Proved, lean-missing" (unverifiable); it now also has a re-checked FAR certificate (basis `certificate`). The Lean claim is still unverified.
New dependency: `pip install python-sat` for the FAR rungs (without it they report UNAVAILABLE, the contract SKIP).

### Deciders still to implement for this migration step

| # | Decider | Why it is still needed |
|---|---|---|
| D1 | **Bouncer decider, stronger engine** (gap G4). **Stage 2k part 2 (2026-11-10): BUILT as the `ruleset` decider (`ruleset.py`, `ruleset_check.py`): lemmas with explicit hints, induction on one parameter, nested loops; 38 of the 86 open nested-loop bouncers proved (112 of 501 certificate-proved); exponential counters (500005, 500011, 500042) still out of reach: needs tape context, word variables, recursive lemmas; see `docs/DECIDERS.md`.** Stage 2k part 1 (2026-11-09): scan `tools/bouncer_scan.py` / `list/catalogue_bouncer_layers.tsv`: the real target is 86 open machines with affine edge shape and poly-like time (not the counters 500005/500011); failure taxonomy and two-parameter design in `docs/DECIDERS.md`; engine still not built.** Attempted stage 2i, negative: see `docs/DECIDERS.md` (loop acceleration in the checker proved 0 of 129 candidates, never used on random machines, removed; the loops are nested with growing run lengths, a two-parameter rule language is needed)** | a first version exists (`bouncer.py`, `bouncer_check.py`, sound, proves 0 of 501). The sqrt-width machines (500006, 500010, 500016, 500022) fail because growing blocks contain inner transfer loops; needs multivariate exponents and proved inner rules (a proof-system style engine) |
| D2 | ~~True WFAR / MITM-WFAR~~ **done for MITM-WFAR (stage 2d)** | integer weights, non-regular languages, from Iijil1's source; proves no list machine at n <= 14 (n = 16 on 4 machines); a non-MITM WFAR definition could not be found |
| D3 | **RepWL tuning to the literature version** - DONE (stage 2e): `repwl3`; proves 500010, none other | see `docs/DECIDERS.md` |
| D4 | ~~Backward reasoning~~ **done (stage 2h)**: `backward.py`, proves 0 of 501 (radius <= 7); halting-segment variant and Ligocki's `Backtracking_Filter` not done | the machines have 1-2 halting cells; the measured result is that the abstract backward path to the start survives every radius |
| D5 | **D5.b done in part (stage 2j):** our own CTL (`ctl.py`: CTL1 idea with a head set; CTL2-4 not reimplemented; proves 0 of 501) and block CPS with history (`bcps_h.py`: Ligocki's CPS configuration, 13 new list machines), both with independent checkers. **Still open:** a converter or cross-check of Ligocki's own CPS/CTL certificates (his run gives no certificate), `Backtracking_Filter.py` run, the **`Enumerate.py` wrapper** over the whole list (D5.a leftovers: `docs/ENUMERATE_D5A.md` was not applied here) | his results are only Claimed; ours are checked |
| D6 | **D6.a mostly done (stages 2j, 2l):** FAR d = 5 at 150k conflicts on the whole list (5 new), `far6b` (d = 5 shared, d = 6) on the whole unproved list (1 new), block CPS with history b <= 12, n <= 3 on the whole unproved list (8 new; 115 to 124 proved), n = 4 / blockdfa b up to 24 / 600k-conflict FAR on 500016 and 500022 (nothing). **Still open:** FAR d >= 5 with a stronger solver (CaDiCaL) / symmetry breaking, bcps_h n >= 4 on the whole list, C port of the n-gram and block CPS searches, blockdfa on machines other than 500016 / 500022 at the larger caps; see `docs/FAR_NEXT.md` | caps still hide proofs: the largest hit this stage came from a checker cap (b <= 8), not a solver cap |
| D7 | **A non-Python second checker** (Lean, gap G1) for the certificate formats | every Proved here rests on same-author Python checkers |
| D8 | **Stage 3-5 consumers**: classification of the decided machines and a check against the community list (G11) | not deciders, but the next steps for the 20 new records |

---


## Stage 3: results, registry, decider integration

**Reading of "stage 3".** The user asked for all current results to be uploaded in an efficient, readable, scalable and reproducible way, without duplicated or non-pertinent material, wired into the automated decider setup, with cheap tests for future deciders. PROCESS.md's own stage 3 (behaviour extraction) is a different thing and is still planned.

**What is in the repo now**

| Item | Where | Reproducible here? |
|---|---|---|
| 27 machine records (`1`, `188190`, `500000`-`500023`, `500127`): status, evidence basis, facts with support, runs, open items | `machines/<id>/result.json`, `NOTES.md`, `m.txt`; index `RESULTS.md` (generated) | strings re-checked against the list; `registry.py validate` |
| 8 Lean files, verbatim from the project | `machines/<id>/proof/` | **five complete proofs compile with Lean 4.15.0** (500009, 500014, 500015, 500019, 500020: only propext, Quot.sound; no sorry, no native_decide); 500011 and 500012 (conditional theorems) compile; 500013's `halts` was started and not run to completion (about 1 h); every `delta` equals the list string |
| Scripts behind stated facts | `machines/<id>/scripts/` (500014-500023) | each has a `reproduce` entry with what was run on 2026-11-01 and the outcome |
| Decider plug-in registry + contract | `tools/deciders/plugins.py`, `tests/deciders_contract.py`, `tests/registry_tests.py` | in `tests/run.py` (97+ checks) |
| Decider output into records | `tools/decide.py` / `triage.py --decide` call `registry.sync`; `decide.py --list --record` | 128 list machines scanned with `--record` (quick tier, no external): only 500127 decided |
| Recipes, history, what was dropped | `docs/RECIPES.md`, `docs/HISTORY.md`, `docs/NOT_MIGRATED.md` | n/a |

**Honest limits of this migration**
* **Unverifiable here:** 500000 (claimed Proved), 500004, 500005, 500010 (conditional Lean claims) and 188190 (partial Lean). Their Lean sources were never in the project; `basis = lean-missing`. 500006-500008 had only bounded checks. The accelerators (hashlife, period-2 macro machine) are lost, so claims of 1e11+ steps (500006, 500008, 500010) are historical. To close: upload those Lean files and re-run `registry.py validate`.
* **Facts are condensed from the project README/build.py/FINDINGS by assistants, not re-derived.** The `reproduce` entries say which are re-run here. 500001-500008, 500010, 500016-500018's numbers are carried over (500016, 500017 and 500018 have script runs for parts only).
* Not migrated: grades/leaderboard (opinion), generated index, `ZOOLOGY_REVIEW.md` (not re-read), reference notes for lost tools, `bb27/`: see `docs/NOT_MIGRATED.md`. Nothing was deleted from the project; the root-level duplicates there (`build.py`, `build 2.py`, `LEADERBOARD.md`, `AUDIT.md`, `README 2.md`, `PROJECT.md`) are stale copies the owner can remove.
* Pipeline stages 3-5 (automatic behaviour extraction, Lean skeletons, verdict) remain planned.

**Gap list changes:** G9 (registry, grades, notes) is done as records plus `RESULTS.md` (grades intentionally dropped). New: G12 re-upload or rebuild the missing Lean files (500000, 500004, 500005, 500010); G13 run `native_decide` for 500013 in the kernel (about 1 hour) or build a verified accelerator.

---

## Stage 2 (2026-10-31): ledger, gaps and optimisation notes

"Stage 2" is taken to mean stage 2 of `PROCESS.md` (deciders with certificates); the project documents contain no separate migration plan, so this was inferred from the repo, where stages 0 and 1 are done. If a different stage 2 was meant, this file is where to correct it.

## 1. Ledger: project tools and where they went

| Project file | Repo location | State |
|---|---|---|
| `claude/tools/fast.c` | `tools/fast.c` | already there; sha256 identical to the project manifest |
| `claude/tools/sim.py` | superseded by `tm.run_ref` (stage 1 cross-check) | not copied (redundant); hash in the project manifest |
| `claude/tools/selfcheck.py`, `MANIFEST.sha256` | superseded by `tests/run.py` | not copied |
| `claude/tools/ngramcps.py` | `tools/legacy/ngramcps_v0.py` | copied verbatim, sha256 matches the manifest; superseded by `tools/deciders/ngram_cps.py` (agrees with it on 120 machines x n = 2, 3; `tests/stage2.py`) |
| `claude/tools/std_taxonomy.py` | `tools/std_taxonomy.py`, output `data/std_classes.json` | copied verbatim, sha256 matches the manifest. `std_classes.json` was regenerated, not byte-compared with the project copy. Belongs to stage 3 (classification); not wired in yet |
| `claude/build.py`, `claude/tools/gen_master.py`, `master_tpl.html`, `machines_master.json`, `MASTER_INDEX.*`, `LEADERBOARD.md` | **not migrated** | stage 5 (registry / grades). About 60 KB of code returned inline by the project tool; no tool in these sessions writes a project document to disk, so a copy would be retyped, which this repo's rules forbid. Needs the files uploaded or attached |
| `claude/machines/*` (FINDINGS, SCRIPTS, 14 Lean files, `bb27/`), `ZOOLOGY_REVIEW.md`, `AUDIT.md`, `PROJECT.md` checklist | **not migrated** | stages 3/4 material and history; same blocker for the long ones |
| `hl.py`, `macro.py`, `indacc.py`/`indnum.py`, `fastsim.c`, `accel.py` | **do not exist** | the project already records that their sources were lost; nothing to migrate |

New in stage 2 (all in the repo): `tools/deciders/{ngram_cps,certcheck,external}.py`, `tools/decide.py`, `tools/verify_cert.py`, `tests/stage2.py` (wired into `tests/run.py`), `list/slice_decide_quick.tsv`, `machines/500127/`.

## 2. What stage 2 found

* **Whole list, quick tier** (9 rungs: n-gram CPS n = 2..4 plain, fixed history 1 and 2, LRU history; 501 machines, 4 min 39 s on 2 cores): **1 machine decided, 500127** (LRU history, n = 3), 500 undecided. See `machines/500127/NOTES.md` for the evidence and the caveats. Table: `list/slice_decide_quick.tsv`.
* **Standard tier on the 24 machines already analysed in the project (500000-500023):** all undecided; see section 2a for the exact rungs. The cubic bells 500009, 500014, 500015 and the proved counters 500019, 500020 are undecided too, so these deciders do not recover the project's hand proofs; they only find the machines that happen to have a small regular certificate.
* `tests/stage2.py` (16 + 2 checks): positive controls (368 of 400 random machines proved, every certificate accepted), corrupted certificates rejected, no halting machine proved (150 random halters for our CPS, 40 for Ligocki CPS, 30 for CTL1-4), agreement with the legacy tool, the recorded negative results for 500019/500020/500023 reproduced, 500013 (halts) not proved, soundness alert when stage 1 saw a halt.

### 2a. Standard tier, machines 500000-500023

Standard tier = 29 rungs (our n-gram CPS up to n = 5 and history variants, Ligocki CPS with block sizes up to 6 and LRU / fixed history, CTL1-4 with three parameter sets). Result: **24 of 24 undecided** (`list/slice_decide_standard_500000_500023.tsv`). Rungs that did not finish: our n = 4 plain hit the context cap on 500008 and 500013; Ligocki CPS block 6 timed out on 500013 and 500016. Two caveats about this run:

* it was run twice: the first time (before CTL was added) 500010 also showed a CPS timeout, the second time the same rung finished with "inconclusive". Wall-clock timeouts under a loaded 2-core machine are not reproducible, so a TIMEOUT means "no answer in the time", never more (improvement 5 below: use a step limit);
* the per-machine seconds in the table are the sum over rungs actually executed in that run; the two runs together took about 25 minutes wall-clock for 24 machines.

## 3. What we do not have yet (gaps), in suggested order

| # | Gap | Why it matters / notes |
|---|---|---|
| G1 | **A checker that is not ours.** `certcheck.py` is Python by the same author as the search. A Lean 4 checker for the CPS certificate format (or a second implementation by someone else) would make "Proved by certificate" unconditional, and would let the 500127 result be reported as a Lean-backed non-halting proof | the README label for decider proofs needs this to be strong. Also: a converter from Ligocki's `--savask-cert` output into our format, so his successes can be verified rather than only claimed |
| G2 | **RepWL for k symbols** with a certificate and checker | the wiki credits RepWL with settling BB(5) machines; the project's list of targets (500010 with block lengths 111/222, 500006, 500008, 500016, 188190, 500007, line 1, 500022) was chosen for it. The bbchallenge Python version is 2-symbol only, so this is a rewrite (about 400 lines in the reproduction) |
| G3 | **FAR / WFAR for k symbols** (DFA/NFA search + checker) | same reason; bbchallenge's solver hard-codes `range(2)`. Its verifier idea (check an NFA is closed under the machine) ports directly |
| G4 | **Bouncer decider for k symbols** (v1 built, weak: see D1) | the sqrt-width machines (500006, 500010, 500016, 500022) have the shape it targets; the reproduction is Rust and 2-symbol |
| G5 | **Block (macro-cell) CPS with certificates** of our own | block sizes 2..10 currently exist only inside Ligocki's CPS (claims only) |
| G6 | **Backward reasoning / halting-segment style deciders** (prove the one or two halting cells unreachable) | the machines here have one or two halting cells (`stage0.json`), which makes backward search cheap to try; Ligocki's `Backtracking_Filter.py` is alphabet-general and not wrapped yet |
| G7 | Ligocki's `Enumerate.py` at higher parameters (`--block-mult`, max-block-size, max-loops), `Quick_Sim.py` / `Macro_Simulator.py` / `Proof_System.py` | not wrapped. `Quick_Sim` ran 2e6 loops on 500014 in 22 s without finding the rule, so it is not yet a replacement for the lost accelerators |
| G8 | **Accelerators** (hashlife, period macro machine, inductive accelerator, fastsim): sources lost | stage 1 is plain C (~2e8 steps/s). Candidates: Ligocki's macro simulator with proof system; a rewrite of the period macro machine; the C++ code in `sligocki/busy-beaver/cpp` |
| G9 | Stage 3 to 5 and the registry: behaviour extraction, family templates, `build.py` / `gen_master.py` / master index / grades, Lean templates and the 14 machine notes | see ledger; blocked on getting the large files into the repo |
| G10 | **CTL certificates** and a better parameter grid for CTL (cutoff / block size / offset are guessed from small examples) | CTL1-4 succeed on about a quarter of random machines, so the wrapper works, but nothing is known about good settings for 6 symbols |
| G11 | **List currency.** The list is the 870,085-machine one; the community list has shrunk (545,005 in March 2026 per the project notes). 500127 being decided by a small certificate suggests some list entries are already decided elsewhere | check against the current community list before spending effort; network access for this was not tried |

## 4. What could be improved in what exists

1. **Search speed.** `ngram_cps.decide` repeats full passes over all contexts until nothing changes. A semi-naive worklist (re-expand only contexts whose continuation prefix gained a new symbol) removes the repeated passes. A C/C++ port with interned n-grams should be 50-100x faster; this decides how far n and the history can be pushed (n = 4 with history hits the 200k-context cap on 500008 and 500013 at the standard tier).
2. **Ladder order from data.** Only one rung has ever succeeded on a real holdout (rung 9 of 9). Record which rung proves which machine and reorder; a smarter step is to choose history / n from the transition table (for example, history length = number of distinct (state, symbol) pairs a cell can see).
3. **Alphabet reduction before the search**: drop never-written symbols and never-read cells (stage 0 already computes them) so the augmented alphabets are smaller.
4. **Certificates in the README label:** record the checker version (`certcheck.VERSION`) in `stage2.json` so that a later checker change can invalidate old results. The cache key already includes it.
5. **Ligocki wrappers** start a Python process per attempt (0.2 s each). Importing `CPS`/`CTL` in-process, with the pinned commit on `sys.path`, would remove that and allow a hard step limit instead of a wall-clock timeout.
6. `tests/run.py` now takes about 2 minutes (the stage 2 group is about 1 minute); the CTL checks in `tests/stage2.py` dominate and could use fewer machines.

## 5. Optimisation for running the deciders

* **Cache is per attempt** (`.cache/stage2/`, gzip JSON, key = string + decider + parameters + code versions), so re-running a tier is free; moving to a higher tier reuses everything below it. The cache is not committed. The summary TSV and the `stage2.json` / certificate of decided machines are.
* **Use tiers.** Quick (9 rungs, about 1 s per machine, 4.6 min for the list on 2 cores) first; standard (29 rungs, minutes per hard machine, worst case about 4 min per machine because of the 60-120 s timeouts); deep only for chosen machines. The expensive rungs are n = 4/5 with history (context cap) and Ligocki CPS with block size 6 (timeouts), so for a batch run the standard tier as `--no-external` first.
* **Only 2 cores** are available here: `--jobs 2`. Per machine the rungs are sequential and each has its own `secs` cap.
* **No duplicate work across the list:** the 501 machines have 501 distinct behavioural canonical keys, so de-duplication by canonical form (mirror, symbol relabelling) would save nothing on this slice.
* **Early exits:** an abstract halting context ends a rung at once (a rung that is going to fail usually fails in milliseconds); a verified proof ends the ladder.
* **Stage 1 first** (`triage.py <id> --decide`): if stage 1 has seen a halt the decider results are refused.

* **D5.a done (stage 2m):** Ligocki's pipeline (commit 62f9c36e) over all 377 unproved machines, 4 configs: 0 non-halting claims; found halter 500033 (10,708,158,348 steps). `ligocki_macro` plugin + `macro` tier (claims only). See `docs/DECIDERS.md`; no certificates from upstream.
