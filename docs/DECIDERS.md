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

`python3 tools/deciders/bouncer.py <id> [--budget STEPS]`, tier `bouncer` (also the last non-CTL rung of `standard` and in `deep`). Sweep: `python3 tools/catalogue.py run --set bouncer --out list/catalogue_bouncer.tsv`.

**Result on the list: 0 of 501 proved** (budgets 300,000 and 1,500,000 steps, mirror image tried too; 226 s for both). 117 machines yield a consistent family S(n) from the trajectory, but in every one the symbolic step is rejected by the checker: the sweeps cross growing blocks whose cells run their own inner transfer loops (77 of 112 block traversals exit by the near end), and the checker's chain rule needs one copy to be crossed in one pass. So the decider as built does **not** decide holdout or near-holdout machines. It is sound and decides simple bouncers (random machines: one growing block with literal ends), but every such machine tried (4 with 7 to 24 symbolic steps) was already decided by n-gram CPS in the standard tier.

How it works (no published k-symbol decider of this kind was found; the BB(5) bouncers are Rust and 2-symbol):
1. Simulate and record every moment the head reaches a new leftmost cell: state, step, tape to its right.
2. For strides 1,2,3,4,6,8,12,24 cut each recorded tape into literal cells and maximal periodic runs u^e (period <= 12); find the longest recent window with identical shape whose exponents grow affinely. That gives a family S(n) = literals and blocks w^(a*n+b).
3. The checker proves "S(n0) is reached at step T0" by concrete simulation, and "S(n) reaches S(n+1) for all n >= n0" by symbolic simulation on S(n): a whole block (or a group of g copies with g | a) crossed in one move if one pass leaves it in the entering state; otherwise one copy is peeled off. Normal forms make equal tapes compare equal. Induction then gives non-halting.
Soundness: `bouncer_check.py` shares no code with `bouncer.py`; `tests/bouncer_test.py` (random corpus, transplant onto halting mutants: 21 tried, none accepted) and the contract corruptions. A failure proves nothing.
Needed to reach the holdouts: multivariate exponents with proved inner rules (Ligocki-style proof system), i.e. a different engine. Listed as D1 in `MIGRATION.md`.

## Soundness evidence (what stands behind the counts)

* a separate checker per certificate kind (`certcheck.py`, `block_cps_check.py`, `repwl_check.py`, `far_check.py`), each with its argument in the docstring; the macro step the checkers use (`macro_ref.py`) is separate code from the search's (`macro.py`) and the two were compared on 1,920 random steps
* `tests/stage2b.py`: no machine that halts within 20,000 steps is proved by any of 7 parameter sets (100 halters); no certificate is accepted for a machine mutated so that it halts (126 mutants, replaced-by-halt and flipped transitions); FAR weights are 1 along simulated runs and a random configuration of weight 1 never reaches weight 0 in one step; the two RepWL normal-form implementations agree on 3,000 random halves; block CPS with b = 1 agrees with n-gram CPS on 240 runs
* `tests/deciders_contract.py`: positive and negative controls (including 500013, which halts after 3,398,524,063 steps) and corruption tests per decider

## Caveats

* A checker is independent code by the same author; none of these proofs is a Lean proof. The README label for them is Proved by a re-checked certificate, as for 500127.
* The FAR family here is defined in `far.py` (forward invariant over Boolean matrices) rather than copied from the literature; the wiki pages for FAR and WFAR give no formal definition, so it was derived and proved sound from scratch. Its relation to the BB(5) FAR/WFAR verifiers (Coq-BB5) is not established.
* The list may already be partly decided elsewhere (gap G11 in `MIGRATION.md`): a proof here does not mean the machine was open in the community.
