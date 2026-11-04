# Decider capability catalogue (stage 2b)

Measured by `python3 tools/catalogue.py run --set grid --src list` (every rung separately, every list machine, 5 s / 20,000-conflict caps) and `--set deepfar` (FAR, d = 4, separate automata, NFA, 150,000 conflicts). Raw rows: `list/catalogue_grid.tsv`, `list/catalogue_deepfar.tsv`. Every proof counted here was re-checked by its independent checker before it was counted. **This says nothing about machines left undecided.**

## Result

* **20 of the 501 list machines are proved non-halting** by the new deciders (certificates in `machines/<id>/auto/`, records in `machines/<id>/result.json`): 500000, 500001, 500038, 500084, 500138, 500145, 500177, 500195, 500207, 500228, 500250, 500281, 500329, 500382, 500390, 500395, 500421, 500436, 500443, 500461.
* Together with the earlier 500127 (n-gram CPS with LRU history) that is 21 of 501.
* By family: FAR 19 machines, block CPS 1, RepWL 0.
* Every rung except the d >= 3 NFA FAR ones costs well under 0.2 s per machine on average; a whole-list pass of the quick tier is minutes.

## Per-rung table

| rung | proved | unique to it | LIMIT | total s | mean ms |
|---|---|---|---|---|---|
| repwl b=1 L=2 m=2 | 0 | 0 | 373 | 14.4 | 29 |
| repwl b=1 L=3 m=3 | 0 | 0 | 346 | 21.9 | 44 |
| repwl b=1 L=4 m=3 | 0 | 0 | 345 | 23.8 | 48 |
| repwl b=1 L=6 m=4 | 0 | 0 | 380 | 36.0 | 72 |
| repwl b=2 L=2 m=2 | 0 | 0 | 399 | 26.0 | 52 |
| repwl b=2 L=3 m=3 | 0 | 0 | 396 | 54.9 | 110 |
| repwl b=2 L=4 m=3 | 0 | 0 | 396 | 57.6 | 115 |
| repwl b=2 L=6 m=4 | 0 | 0 | 409 | 77.0 | 154 |
| repwl b=3 L=2 m=2 | 0 | 0 | 387 | 36.1 | 72 |
| repwl b=3 L=3 m=3 | 0 | 0 | 334 | 62.1 | 124 |
| repwl b=3 L=4 m=3 | 0 | 0 | 333 | 68.5 | 137 |
| repwl b=3 L=6 m=4 | 0 | 0 | 404 | 87.2 | 174 |
| repwl b=4 L=2 m=2 | 0 | 0 | 410 | 52.8 | 105 |
| repwl b=4 L=3 m=3 | 0 | 0 | 420 | 87.4 | 174 |
| repwl b=4 L=4 m=3 | 0 | 0 | 420 | 90.9 | 181 |
| repwl b=4 L=6 m=4 | 0 | 0 | 429 | 89.0 | 178 |
| block_cps b=1 n=2 | 0 | 0 | 0 | 0.0 | 0 |
| block_cps b=1 n=3 | 0 | 0 | 0 | 0.1 | 0 |
| block_cps b=1 n=4 | 0 | 0 | 0 | 0.4 | 1 |
| block_cps b=2 n=2 | 0 | 0 | 0 | 0.2 | 0 |
| block_cps b=2 n=3 | 0 | 0 | 1 | 1.7 | 3 |
| block_cps b=2 n=4 | 0 | 0 | 17 | 8.3 | 17 |
| block_cps b=3 n=2 | 0 | 0 | 1 | 1.5 | 3 |
| block_cps b=3 n=3 | 0 | 0 | 25 | 9.1 | 18 |
| block_cps b=3 n=4 | 0 | 0 | 82 | 23.6 | 47 |
| block_cps b=4 n=2 | 0 | 0 | 11 | 5.0 | 10 |
| block_cps b=4 n=3 | 1 | 1 | 70 | 20.4 | 41 |
| block_cps b=4 n=4 | 0 | 0 | 146 | 41.0 | 82 |
| block_cps b=5 n=2 | 0 | 0 | 37 | 11.5 | 23 |
| block_cps b=5 n=3 | 0 | 0 | 123 | 32.5 | 65 |
| block_cps b=5 n=4 | 0 | 0 | 209 | 61.9 | 124 |
| far d=1 shared nfa | 0 | 0 | 0 | 0.0 | 0 |
| far d=2 shared nfa | 0 | 0 | 0 | 1.4 | 3 |
| far d=2 shared dfa | 0 | 0 | 0 | 0.6 | 1 |
| far d=2 split nfa | 2 | 0 | 0 | 4.3 | 9 |
| far d=2 split dfa | 0 | 0 | 0 | 0.6 | 1 |
| far d=3 shared nfa | 0 | 0 | 2 | 60.3 | 120 |
| far d=3 shared dfa | 0 | 0 | 0 | 2.1 | 4 |
| far d=3 split nfa | 10 | 0 | 421 | 225.0 | 449 |
| far d=3 split dfa | 0 | 0 | 0 | 2.1 | 4 |
| far d=4 shared nfa | 2 | 0 | 475 | 353.6 | 706 |
| far d=4 shared dfa | 0 | 0 | 0 | 4.8 | 9 |
| far d=4 split nfa | 13 | 0 | 488 | 287.3 | 573 |
| far d=4 split dfa | 0 | 0 | 0 | 4.6 | 9 |
| far d=5 shared nfa | 3 | 0 | 498 | 449.7 | 898 |
| far d=5 shared dfa | 0 | 0 | 0 | 10.0 | 20 |
| far d=5 split nfa | 10 | 0 | 491 | 351.8 | 702 |
| far d=5 split dfa | 0 | 0 | 0 | 9.5 | 19 |
| far d=4 split nfa conflicts=150000 | 19 | 6 | 479 | 3190.3 | 6368 |

"Unique to it" is relative to every other rung in the two sweeps. LIMIT = the conflict / config / context cap was hit: no answer, not a refutation.

## Which machine, which cheapest proving rung

| machine | cheapest rung | s | rungs that prove it |
|---|---|---|---|
| 500000 | far d=4 split nfa | 0.12 | 3 |
| 500001 | far d=3 split nfa | 0.03 | 4 |
| 500038 | far d=3 split nfa | 0.01 | 5 |
| 500084 | far d=3 split nfa | 0.04 | 4 |
| 500138 | far d=4 split nfa | 0.52 | 2 |
| 500145 | far d=4 split nfa conflicts=150000 | 1.29 | 1 |
| 500177 | far d=3 split nfa | 0.10 | 4 |
| 500195 | far d=3 split nfa | 0.03 | 4 |
| 500207 | far d=4 split nfa conflicts=150000 | 0.90 | 1 |
| 500228 | far d=2 split nfa | 0.00 | 7 |
| 500250 | far d=4 split nfa conflicts=150000 | 1.70 | 1 |
| 500281 | block_cps b=4 n=3 | 0.39 | 1 |
| 500329 | far d=4 split nfa | 0.25 | 2 |
| 500382 | far d=4 split nfa conflicts=150000 | 1.85 | 1 |
| 500390 | far d=5 split nfa | 0.03 | 4 |
| 500395 | far d=2 split nfa | 0.00 | 7 |
| 500421 | far d=4 split nfa conflicts=150000 | 0.88 | 1 |
| 500436 | far d=4 split nfa | 0.10 | 3 |
| 500443 | far d=3 split nfa | 0.02 | 4 |
| 500461 | far d=4 split nfa conflicts=150000 | 0.66 | 1 |

## What each family can and cannot do (observed)

* **FAR with separate left and right automata (generalised FAR), NFA**: the only family that decided many list machines. d = 2 and 3 are cheap; d = 4 needs a large conflict budget (13 machines at 20,000 conflicts, 19 at 150,000, so the cap hides proofs). One shared automaton (classic FAR shape) decided fewer; **deterministic** automata decided none of the 501 (they do decide random machines).
* **Block CPS**: one list machine (500281: b = 4, n = 3, 98,418 contexts, 55 blocks). Costs grow fast with b and n (LIMIT counts in the table).
* **RepWL (our variant, cell or block level)**: no list machine. On the seeded random corpus it proves about as many machines as the others, so the code works; the list machines simply do not close under the normal form used here (halves exceed the cap or a halting block becomes reachable). Not a verdict on the method: see "still to implement".
* The n-gram CPS rungs already in the ladder decided only 500127. The new families decide machines that n-gram CPS cannot (all but 500127 among the 20).

## Bouncer decider (stage 2c)

**Ability notice: sound, but proves 0 of the 501 list machines and does not decide the sqrt-width holdouts it was aimed at (500006, 500010, 500016, 500022). It is published in its current form as a first version; "no proof" from it means nothing.**

`python3 tools/deciders/bouncer.py <id> [--budget STEPS]`, tier `bouncer` (also the last non-CTL rung of `standard` and in `deep`). Sweep: `python3 tools/catalogue.py run --set bouncer --out list/catalogue_bouncer.tsv`.

**Result on the list: 0 of 501 proved** (budgets 300,000 and 1,500,000 steps, mirror image tried too; 226 s for both). 117 machines yield a consistent family S(n) from the trajectory, but in every one the symbolic step is rejected by the checker: the sweeps cross growing blocks whose cells run their own inner transfer loops (77 of 112 block traversals exit by the near end), and the checker's chain rule needs one copy to be crossed in one pass. So the decider as built does **not** decide holdout or near-holdout machines. It is sound and decides simple bouncers (random machines: one growing block with literal ends), but every such machine tried (4 with 7 to 24 symbolic steps) was already decided by n-gram CPS in the standard tier.

How it works (no published k-symbol decider of this kind was found; the BB(5) bouncers are Rust and 2-symbol):
1. Simulate and record every moment the head reaches a new leftmost cell: state, step, tape to its right.
2. For strides 1,2,3,4,6,8,12,24 cut each recorded tape into literal cells and maximal periodic runs u^e (period <= 12); find the longest recent window with identical shape whose exponents grow affinely. That gives a family S(n) = literals and blocks w^(a*n+b).
3. The checker proves "S(n0) is reached at step T0" by concrete simulation, and "S(n) reaches S(n+1) for all n >= n0" by symbolic simulation on S(n): a whole block (or a group of g copies with g | a) crossed in one move if one pass leaves it in the entering state; otherwise one copy is peeled off. Normal forms make equal tapes compare equal. Induction then gives non-halting.
Soundness: `bouncer_check.py` shares no code with `bouncer.py`; `tests/bouncer_test.py` (random corpus, transplant onto halting mutants: 21 tried, none accepted) and the contract corruptions. A failure proves nothing.
Needed to reach the holdouts: multivariate exponents with proved inner rules (Ligocki-style proof system), i.e. a different engine. Listed as D1 in `MIGRATION.md`.

## MITM-WFAR (stage 2d): weighted automata with integer weights

`python3 tools/deciders/wfar.py <id> [--n N] [--w PAIRS] [--mem M] [--nodes CAP] [--backend py|c]`, tier `wfar` (one rung also in `standard`, two in `deep`). Sweep: `python3 tools/catalogue.py run --set wfar --out list/catalogue_wfar.tsv`.

**What it is.** The method is Iijil1's MITM-WFAR (https://github.com/Iijil1/MITMWFAR, MIT, Zenodo 10.5281/zenodo.14914502), re-implemented here for any alphabet (the original is Go and was only run on BB(5) machines). Two deterministic automata read the tape left and right of the head towards the head; each transition carries an **integer weight**. A configuration is abstracted to (TM state, head symbol, left WA state, right WA state) plus the SUM of the two weights, and the accept set stores an **interval** of allowed sums per tuple. The accepted set is forward-closed, contains the start, and contains no halting cell, so the machine never halts. With all weights 0 this is the regular MITM-DFA; with weights the language is not regular (counting is possible). "Special sets" prune impossible sums: a WA state not reachable after a negative (positive) weight can only add a non-negative (non-positive) amount, so two such states force the sum to be >= 0 (<= 0).

**Files.** `wfar.py` (search + certificate assembly), `wfar_search.c` (C core, compiled on first use into `.cache/wfar/`, needs gcc; if it cannot be built the Python backend is used), `wfar_check.py` (independent checker; its docstring has the soundness argument), tests `tests/wfar_test.py` and the contract entries in `plugins.py`.

**Differences from the original (deliberate).**
* Only symbols that can occur on the tape (blank + everything a non-halting transition writes) are enumerated, for the predecessor enumeration, the special sets and the search. Real tapes contain no other symbol, so this is sound and keeps automata small for 6 symbols.
* Special sets are derived by the checker itself (the maximal ones) instead of being trusted from the certificate.
* Accept-set derivation: worklist with interval widening (a bound is dropped once the interval is wider than 1000, like the original) and clamping by the special sets; it is deterministic. Soundness never depends on it: the checker re-verifies everything.
* The budget is a node count (`nodes`), not wall time, so results are reproducible.
* Search as in the original: iterative in the exact number n of chosen non-dead automaton transitions; closure over (q, a, ls, rs) ignoring weights picks a transition that leads to the dead state and branches (fresh state or any live state); a closed pair gets up to `--w` weight pairs (+1 on one left transition, -1 on one right transition, and after the first pair also the reverse), optionally after `--mem` rounds of "memory" (states replaced by the last transition used).
* **"WFAR" without MITM**: no source or definition of a separate non-MITM WFAR could be found (the wiki page for MITM-WFAR is a stub and says only that it is a variation of FAR based on weighted automata). What is implemented is MITM-WFAR; our Boolean FAR (`far.py`) remains the matrix-based regular relative. The earlier ledger item D2 is therefore done for MITM-WFAR only.

**Tests (all in `tests/wfar_test.py`, 17 checks, about 2 minutes; contract: 43 checks for this decider).**
1. The 17 certificates Iijil1 published (`tests/data`, MIT) are all accepted by our checker. Our search re-proves 14 of those 17 machines (12 at n = 9, one weight pair, memory 1; two more at n = 13); all use non-zero weights. **Three are not reproduced** (their published automata have 186 to 237 live transitions, i.e. deeper-memory runs; we tried n up to 14 with memory up to 3 and found nothing), so we do not claim equal strength to the original at its largest settings.
2. The C core and the Python reference visit the same number of nodes and produce the identical certificate on 22 machines (18 with a proof): this checks the C port.
3. 290 random machines (2-state 6-symbol, 2-state 3-symbol, 3-state 2-symbol; 36 halt within 2e5 steps): 252 certificates found, all accepted; none of the halting machines is proved.
4. Semantics: along simulated runs of 60 proved machines, the 8 fixed weighted 2-state 6-symbol machines and the 17 community machines, every configuration's actual (state, symbol, WA states, weight sum) is inside the accept set with the sum inside its interval; special-set claims hold on 9,600 random words; the memory transform preserves the weight of 2,400 random words.
5. Transplant: 120 certificates applied to mutants that halt within 2e5 steps: none accepted.
6. Differential against the original Go verifier (fetched at the pinned commit `3937731f`, built with go; test is SKIPPED without go or network): it accepts the 17 community certificates after our JSON round trip and 25 of our own; on all cross-pairs of community machines and certificates, and on 153 random mutations of certificates (60 of them still valid) the two checkers return the same verdict.
Contract corruptions the checker must reject (each positive control): start tuple removed, start interval excluding 0, tuples removed, leading-blank invariant broken on either side, truncated WA, halting cell accepted, empty accept set, certificate used for another machine.

**Result on the list: no new machine.** Parameters (every one a separate rung, `list/catalogue_wfar.tsv`): n = 10 / 12 / 14 with one weight pair, n = 12 with memory 1, n = 10 with two weight pairs (memory 0 and 1); 501 machines, 18 minutes on 2 cores. Proved: **500177, 500228, 500395** (certificates re-checked, stored as `machines/<id>/auto/wfar_cert.json`). All three were already proved by FAR, and all three WFAR certificates have **all weights 0**, i.e. they are plain MITM-DFA proofs: no list machine was decided by a non-regular language. A deeper probe (n = 16, one weight pair, 40 to 105 s each, 46 to 105 million nodes) on 500006, 500010, 500016, 500022 found nothing. Cost grows about 25x per +2 in n (n = 14: 3.9 s mean per machine, n = 16: about 85 s).

**Demonstrated capability.** Weights matter: eight 2-state 6-symbol machines found by a random hunt are proved with non-zero weights (`WEIGHTED_2x6` in the tests); for two of them no MITM-DFA proof exists up to n = 10 (weights off), and for one Boolean FAR with 2 or 3 states fails. That is evidence that the weighted family is strictly stronger inside the searched bounds; it is not a proof that those languages are non-regular.

**Not done / limits.** n >= 16 is out of reach for a whole-list pass in this environment; the search tries only the (+1, -1) weight pair (the original's `-w` option does the same); no weights larger than 1 are tried directly; the three unreproduced community machines; no Lean certificate checker (item D7).

## Soundness evidence (what stands behind the counts)

* a separate checker per certificate kind (`certcheck.py`, `block_cps_check.py`, `repwl_check.py`, `far_check.py`, `bouncer_check.py`, `wfar_check.py`), each with its argument in the docstring; the macro step the checkers use (`macro_ref.py`) is separate code from the search's (`macro.py`) and the two were compared on 1,920 random steps
* `tests/stage2b.py`: no machine that halts within 20,000 steps is proved by any of 7 parameter sets (100 halters); no certificate is accepted for a machine mutated so that it halts (126 mutants, replaced-by-halt and flipped transitions); FAR weights are 1 along simulated runs and a random configuration of weight 1 never reaches weight 0 in one step; the two RepWL normal-form implementations agree on 3,000 random halves; block CPS with b = 1 agrees with n-gram CPS on 240 runs
* `tests/deciders_contract.py`: positive and negative controls (including 500013, which halts after 3,398,524,063 steps) and corruption tests per decider

## Caveats

* A checker is independent code by the same author; none of these proofs is a Lean proof. The README label for them is Proved by a re-checked certificate, as for 500127.
* The FAR family here is defined in `far.py` (forward invariant over Boolean matrices) rather than copied from the literature; the wiki pages for FAR and WFAR give no formal definition, so it was derived and proved sound from scratch. Its relation to the BB(5) FAR/WFAR verifiers (Coq-BB5) is not established.
* The list may already be partly decided elsewhere (gap G11 in `MIGRATION.md`): a proof here does not mean the machine was open in the community.
