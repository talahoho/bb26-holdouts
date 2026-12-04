# Decider capability catalogue (stage 2b)

Measured by `python3 tools/catalogue.py run --set grid --src list` (every rung separately, every list machine, 5 s / 20,000-conflict caps) and `--set deepfar` (FAR, d = 4, separate automata, NFA, 150,000 conflicts). Raw rows: `list/catalogue_grid.tsv`, `list/catalogue_deepfar.tsv`. Every proof counted here was re-checked by its independent checker before it was counted. **This says nothing about machines left undecided.**

## Result

* **(Stage 2j raised this to 74: see the section below.) 56 of the 501 list machines have a certificate proof of non-halting** from the stage 2 deciders: 20 in the first sweep, 500127 (n-gram CPS), 500010 (RepWL in the literature form, stage 2e) and 34 more from the block-DFA closure (stage 2f; two of them, 500019 and 500020, already had Lean proofs) (certificates in `machines/<id>/auto/`, records in `machines/<id>/result.json`): 500000, 500001, 500038, 500084, 500138, 500145, 500177, 500195, 500207, 500228, 500250, 500281, 500329, 500382, 500390, 500395, 500421, 500436, 500443, 500461 (first sweep); 500010 (RepWL v3); stage 2f: 500006, 500019, 500020, 500021, 500028, 500050, 500082, 500097, 500124, 500133, 500142, 500181, 500209, 500239, 500240, 500260, 500272, 500275, 500303, 500307, 500322, 500340, 500349, 500354, 500360, 500364, 500371, 500377, 500394, 500415, 500445, 500449, 500462, 500483.
* Together with the earlier 500127 (n-gram CPS with LRU history) that is 22 of 501 before stage 2f; 56 after it.
* By family: FAR 19 machines, block CPS 1, RepWL (our earlier variant) 0, RepWL in the literature form (`repwl3`) 1 (500010), block-DFA closure (`blockdfa`) 34 new (41 in all, it re-proves 7 earlier ones).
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

### D1 attempt, stage 2i (2026-11-07): inner-loop acceleration in the checker. Negative result, nothing changed in the shipped decider

What was tried. The checker's symbolic derivation was extended with a **loop rule**: configurations reached during the derivation are kept; when the current one has the same shape as an earlier one (same state, head cell, literals, block words and slopes) and the block exponents differ by constants (exactly one block draining by d, the others growing), the segment between them is a loop body. It is re-derived with the draining exponent lowered to find the least entry exponent M, then iterated k = floor((e - M)/d) + 1 times in one step (k affine in n when d divides the slope). Literal runs that grow in the loop were lifted to blocks of slope 1 so that the body is re-derived for every run length. Conditions that keep the chain-rule decisions (b mod g) identical across iterations were enforced. Soundness argument: induction on the number of iterations, every iteration is a real run.

Measured (budget 300,000, mirror tried, 129 list machines that yield a consistent S(n) family; the same sweep as stage 2c):

| Check | Result |
|---|---|
| List machines proved with the loop rule | **0 of 129** (0 of 501) |
| Random corpus (300 random machines, budget 30,000) | 256 proved, **0 used the loop rule**, 0 unsound (no proved machine halts within 2e5 steps) |
| Final failure of the family on the 129 machines | 56 "block may be empty" (a block is crossed by peeling because no chain rule applies), 51 no closure within 1,500 symbolic steps, 22 negative block exponent |
| Why the loop rule declined (a machine can have several reasons) | no draining/growing pattern 62, exponent-residue condition 31, slope not divisible by d 9, body does not re-derive for longer runs 36 |

Diagnosis (500011 traced by hand; the same picture in 500005, 500009, 500014). The head drains one block of the family (a counter-like transfer: the exponent falls by 2 per round trip) while literal runs on the other side grow by one cell per round trip (`1 5 1` becomes `1^2 5^2 1`, then `1^3 5^3 1`). Round trip number j takes time proportional to j, because the head walks through the growing runs each time (16 steps, then 44, ...). So the loop is **not a fixed body**: its length depends on the run lengths, and the re-derivation with run lengths treated as arbitrary fails because the body consumes the whole run. A proof needs a rule with two parameters (run length and remaining block) proved by induction on the run length: a nested induction, which is what Ligocki's proof system (`Proof_System.py`) and the Rocq-verified BB(5) bouncer deciders encode in their rule languages. The checker's single-parameter symbolic derivation cannot express it.

Decision. The loop rule never fired on a real certificate, so it was **removed again** (a checker path that no positive test exercises is a soundness liability). The shipped bouncer decider and checker are unchanged (`bouncer-1`, `bouncer_check-2`); 359 contract checks pass. 500016 and 500022 were not helped: their tapes at the left-edge events are irregular (500022: a left part with no stable run structure, 167 left-edge events at 3e5 steps with no repeating shape), so even the family S(n) does not exist for them.

What would be needed: a two-level rule language (rules `A^m B^p -> C^m D^(p+m)` with proved inductive steps, nested), a rule inference step (Ligocki's `Proof_System.py` is the available reference), and a certificate checker for the rule set. D1 stays open.


### D1, stage 2k (2026-11-09): which machines are bouncers? Scan and failure taxonomy. No decider change

Tool: `python3 tools/bouncer_scan.py [id ...]` (proves nothing), raw rows `list/catalogue_bouncer_layers.tsv` (501 machines, mirror tried, budget 1.5e6 steps). Two facts measured on the real run: **edge shape** (tape at left-edge events cut into literals and periodic blocks; "affine" = same shape and degree-1 exponents over the last 14 events at some stride) and **time law** (mean ratio of successive left-edge times: < 1.05 poly-like, >= 1.2 exponential-like).

| Edge shape | poly-like | slow | exponential-like | few events |
|---|---|---|---|---|
| affine | **94** | 1 | 17 | 6 |
| none | 203 | 10 | 74 | 85 |
| non-polynomial exponents | 10 | 0 | 1 | 0 |

Findings.
* An affine edge shape alone is not a bouncer. 17 machines have it with exponential time (500042: edge tapes `0 1^n 3 2`, but the interval between edges is a binary-counter-like process on `3 5` words, gaps growing about 1.5x per event). A bouncer certificate would be the wrong tool there.
* **The earlier D1 picture for 500011, 500005, 500009, 500014 was wrong for 500011 and 500005**: they are exponential counters (500011 rule 2 takes 2^(j+4) steps; 500005 takes 17*4^j - 5), not nested bouncers; 500009 and 500014 are polynomial (cubic) and already have complete Lean proofs. 500006 and 500010 (sqrt-width) are already proved by blockdfa / repwl3. The open irregular sqrt-width machines 500016 and 500022 have no edge family at all (shape 'none').
* The real D1 target set is the **94 machines with affine edge shape and poly-like time; 8 are already proved by other deciders, 86 are open**: 500008, 500025, 500030, 500031, 500034, 500036, ... (list in the TSV: `edge_shape = affine`, `time_law = poly-like`, not Proved).
* Failure of the shipped `bouncer-1` / `bouncer_check-2` on these 86 (budget 300,000, first failing peel): **33 have no candidate window** (exponents not affine over a long enough window, or negative slopes); **28 fail where a block is entered and the head leaves again by the near side in the same state** (reflecting block); **14 near side with a state change**; **11 cross the block with a state change that the group rule cannot repair** (slope not divisible). 0 proved.
* Traced 500030 (`near`, same state): two blocks, `5^(2n+17)` left of the head and `3^(n+8)` right of it; every round trip drains one cell of each, while literal runs `2^k` (left) and `5^k` (right) grow by one per trip. Round trip k walks across both runs, so its length depends on k. This is the nested loop of stage 2i, now seen on ordinary machines, not only on the four named ones.

What a proof needs (design, not built). Exponents as linear forms a*n + c*k + b over two parameters (outer sweep n, inner round trip k). Certificate = S(n), an inner invariant C(k), a bound K(n) = alpha*n + beta, and three symbolic claims proved by the same exact derivation: S(n) -> C(0); C(k) -> C(k+1) for 0 <= k < K(n); C(K(n)) -> S(n+1). The grown literal runs appear in C(k) as blocks with exponent k + const, so the existing chain rule crosses them in one move. Non-negativity of every exponent must be checked over the region n >= n0, 0 <= k <= K (extreme points (n0,0), (n0,K(n0)) and the rays (1,0), (1,alpha)). Inference: take turn configurations between two long-run edge events and match one whose shape repeats with constant exponent change. Not implemented: it needs a new checker (`bouncer2_check.py`) with the full soundness suite (halting-mutant transplants, deletion tests, random corpus), and the 33 no-window machines need windows with non-affine or periodic exponents first.

Tests run for this stage: the unchanged suite, `python3 tests/run.py`: 592 checks, 0 failed (6.5 min); `registry.py validate`: 92 records, 0 errors. Nothing was proved in part 1; `bouncer-1` / `bouncer_check-2` are unchanged. **Part 2 (next section) built the two-level engine from this design.**

### D1 built, stage 2k part 2 (2026-11-10): the rule-set decider `ruleset` (nested loops as lemmas). 38 new list machines proved

Files: `tools/deciders/ruleset.py` (search), `tools/deciders/ruleset_check.py` (independent checker; its docstring has the full soundness argument), plug-in `RuleSet` (`plugins.py`), tier `ruleset` (also one rung in `standard`), tests `tests/ruleset_test.py` (group in `tests/run.py`), stored certificates `list/ruleset_certs/c<id>.json` (also `machines/<id>/auto/cert_ruleset.json.gz`).

**Certificate.** Affine forms over several natural-number parameters; whole-tape rules ("lemmas") `lhs ->* rhs` for all parameter values above their lower bounds; each rule is proved by exact symbolic simulation (real steps, the chain rule for blocks, peeling) that may use EARLIER lemmas; the proof is a list of explicit hints "apply lemma k with these values", so the checker needs no unification, only substitution, normal forms and equality. A rule may be proved by induction on one parameter (base case with the parameter at its bound without self use; step case with self use only at a provably smaller value). Top level as the bouncer: S(n0) is reached at step T0 by real simulation, and the top rule S(n) ->* S(n+1) is proved with lemmas. Non-halting follows by induction on n. Everything is exact and step-count free.

**Search.** Family S(n) from the bouncer's left-edge events. While simulating S(n) ->* S(n+1) symbolically, configurations since the last lemma are kept; the same shape (state, head, sequence of cells / literal runs / blocks) with constant exponent changes marks a loop trip. Changing items become parameters (drains get lower bounds from |delta|, growers from the instance), the trip rule R is proved recursively (inner loops become lemmas first, which gives the nesting), the iterated rule T(s) = s+1 trips is built mechanically and proved by induction ([R] as base, [R, T(s-1)] as step), and T is applied from the earlier configuration with the trip count at which the first drain reaches its bound (an affine form; integrality by divisibility). A failed candidate is discarded; nothing is trusted until `ruleset_check` accepts.

**Result on the list: 38 new machines proved, 112 of 501 certificate-proved in all (74 + 38).** 500030, 500031, 500034, 500036, 500045, 500072, 500086, 500089, 500095, 500098, 500102, 500108, 500135, 500137, 500174, 500178, 500231, 500255, 500264, 500265, 500273, 500287, 500289, 500291, 500293, 500301, 500318, 500375, 500410, 500413, 500417, 500428, 500434, 500438, 500446, 500455, 500477, 500495. They are exactly the nested-loop bouncers of the stage 2k taxonomy: 38 of the 86 open candidates (44 %); certificates have 2 to 24 lemmas (4 to 48 lemma applications), mirrored in 2. Time 0.04 to 40 s per machine. The remaining 48 candidates: 33 have no usable edge window, 10 hit the time limit (long derivations), 5 need a case split ("block may be empty"), which is not implemented.

**Tests (`tests/ruleset_test.py`; all pass).** (1) Regression: every `bouncer-1` certificate found on random machines (236 of 300 tried in the first run) is accepted by the rule-set checker and by `bouncer_check`. (2) The 38 stored certificates re-checked; 6 sampled machines re-found by the search. (3) Semantics: every lemma and the top rule of 8 certificates, run on the REAL machine for 360 concrete parameter combinations, reaches exactly its rhs without halting. (4) 160 corrupted certificates rejected (rhs changed, hint removed or mis-instantiated, hint below a lower bound, induction removed, self call not decreasing / increasing / removed, base bound changed, lemma order reversed, T0 or shift changed, lemma deleted, mirror flipped). (5) 60 mutants that halt within 2e5 steps reject every transplanted certificate. (6) Random corpus: 400 machines, 305 proved, all accepted, none halts within 2e5 steps (the reduced size in `run.py`: 200 machines). Also: all 38 machines simulated 2e6 steps without halting. Full suite after this stage: `python3 tests/run.py` 634 checks, 0 failed (reduced sizes in `run.py`: 160 / 200 random machines: 124 bouncer-1 certificates accepted, 159 of 200 random machines proved, none halts); contract: 465 checks; `registry.py validate`: 130 records, 0 errors. Caveats as for every certificate here: independent code, same author, not a Lean proof (item D7).

**Not done / limits.** Whole-tape lemmas only: no tape context and no word variables, so it cannot express the counter increment of a binary-counter machine, and **the exponential counters are not reached** (500005, 500011, 500042, 500018 ...): they never repeat a loop shape because the counter word changes content, so the derivation just simulates until the time limit. Needed for them: lemmas with an opaque tail (context), symbol / word variables, recursive lemmas whose proof applies the lemma twice (Hanoi style), and an exponent language with 2^x atoms for the round internals of 500005. No case splits (5 candidates). 33 candidates have no window because the exponents at edge events are not affine over a long window (periodic / quasi-affine); the inference from turn configurations is not done.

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

## RepWL in the literature form (stage 2e): `repwl3`

`python3 tools/deciders/repwl3.py <id|string> [--b B] [--T T] [--max-configs N] [--cert FILE]`, tier `repwl3` (17 rungs, b = 1 ... 222). Sweeps: `python3 tools/catalogue.py run --set repwl3` (b <= 16, T <= 4) and `--set repwl3big` (large block sizes). Raw rows: `list/catalogue_repwl3.tsv`, `list/catalogue_repwl3big.tsv`. This is migration item D3.

**What it is.** RepWL (Repeated Word List) by mxdys (Coq-BB5), reproduced by savask and the bbchallenge community (decider-repeated-word-list-reproduction, 2 symbols). A half tape is a list of items `B^k` or `B^k+` over ONE block B of b cells; counts k >= T collapse to `B^T+`. The machine is run as a macro machine over blocks (macro state 2q+e, e = side of entry); facing a plus item the search branches into "exactly k" and "at least k+1". Success: the set of normal-form configs is closed and none reads a halting transition. Periodic behaviour of period p is captured by choosing b a multiple of p, so (b, T) is the tuning grid. Our earlier `repwl.py` (kind `repwl`) differs: it folds arbitrary words into w+ and forgets counts; it stays in the pipeline.

**Files.** `repwl3.py` (search), `repwl3_check.py` (independent checker, shares no code; soundness argument in its docstring), plug-in `RepWL3` in `plugins.py`, tests `tests/repwl3_test.py`.

**Differences from the Python reproduction (all sound; each only enlarges what is provable).** Trailing blank blocks are dropped; a block in which the machine provably never leaves (Brent cycle detection on the inner state) is a dead end, not a timeout; any alphabet and number of states; deterministic budgets (configs, items per half, block steps) instead of only wall time.

**Tests (`tests/repwl3_test.py`, 6 groups).**
1. All 140 published BB(5) (b, T) parameter rows tried: our search proves them and the checker accepts every certificate (6576 of 6576 published machines were also run once with 0 checker rejections).
2. Search and checker agree on normal form, push, take (3000 random halves) and on block simulation (2400 random machine/block pairs, including never-leaving blocks).
3. Soundness corpus: 450 random machines (64 halt within 1e5 steps): every certificate found is accepted; no halting machine is proved.
4. Semantics: along simulated runs of proved machines (36,724 block crossings) every real configuration lies in a listed config's set.
5. Transplant: certificates applied to 60 mutants that halt: none accepted.
6. Differential against the bbchallenge reproduction (vendored data under CC-BY, see `tests/data/README_repwl.md`): it proves the published machines with their parameters (30 of 30 tried) and on random 5-state 2-symbol machines we prove everything it proves (and more).
Contract: corruption tests for the checker (block table, normal form, start config, missing successor, halting block, certificate for another machine) plus positive/negative controls.

**Result on the list: one new machine, 500010.** The small grid (b <= 16, T <= 4) proves 0 of 501. The large grid proves 500010 at b = 111 with T = 2 or 3 and at b = 222 with T = 2 (`machines/500010/auto/cert_repwl3.json.gz`, status Proved / certificate). The other sqrt-width holdouts 500006, 500016 and 500022 are not proved at any of 32 block sizes tried; 500014 always reaches a halting cell in the abstraction. Failures are dominated by unbounded half growth or config explosion.

**Not done.** The unspecified "RepWL inside FAR" hybrid is not built (no source defines it; FAR over block symbols is the nearest sound idea). No Lean checker. Larger b / T with more budget for 500006, 500016, 500022 is the obvious next try.

## RepWL with modular exponents (stage 2g): `repwlmod`

`python3 tools/deciders/repwlmod.py <id|string> [--b B] [--T T] [--m M] [--max-configs N] [--cert FILE]`, tier `repwlmod` (64 rungs: b = 1, 2, 3, 4, 6, 8, 12, 16; T = 2, 3; m = 2, 3, 4, 6), catalogue set `repwlmod`. Whole-list run: `python3 tools/decide.py --list --tier repwlmod --no-external --out list/decide_repwlmod.tsv` (22 CPU-minutes).

**What it is.** My own variant, designed from my first reading of "RWL_mod" before I found mxdys' source (which is a different decider, see `blockdfa`). It is `repwl3` with the count above the threshold replaced by a residue: items are exactly k copies of a block (k < T) or "c copies with c >= T and c = r (mod m)". Merging adds residues; taking a block off a modular item gives the residue minus one, plus a second case "exactly T copies" when r = T (mod m). With m = 1 it is `repwl3` (verified: identical verdicts and config counts on 150 random machines). Files: `repwlmod.py`, `repwlmod_check.py` (independent; argument in its docstring), plug-in `RepWLMod`, tests `tests/repwlmod_test.py` (7 checks, 30 s) and 50 contract checks.

**Tests.** (1) reduction to `repwl3` at m = 1; (2) normal form / push / take of search and checker agree on 3000 random halves; (3) 300 random machines (21 halters): 239 certificates all accepted, no halter proved; (4) semantics along runs (48,315 block crossings) against a regular-expression reading of the items (s^k, or s^(T+j) (s^m)*); (5) 81 transplants onto halting mutants rejected; (6) two machines (3-state 3-symbol, 5-state 2-symbol, found by a hunt over 6000 random machines) are proved with m = 2 but not with m = 1 at b = 1, T = 2, so the modulus adds real power. No external reference exists for this variant; the evidence is internal.

**Result on the list: no machine.** 0 of 501 over the 64-rung tier, and 0 of 6 sqrt-width/open machines (500006, 500010, 500014, 500016, 500021, 500022) over a wider grid (b up to 32, T = 2, 3, m = 2, 3, 4, 6, 8, 12 caps, 60,000 configs, 200 items per half): the failures are half-tape growth and config explosion, as for `repwl3`. A modulus on the exponent does not cure that: the problem on these machines is the number of distinct half-tape shapes, not the loss of parity.

**Why `blockdfa` succeeds where this fails.** Both keep counts modulo m. `repwlmod` still lists every half tape as an explicit word of items, so every new arrangement of blocks is a new configuration and the search dies. `blockdfa` keeps only the newest and the oldest few runs and forgets the middle, so unboundedly many arrangements collapse into one automaton state, and the left and right halves are abstracted separately. The lesson of stages 2e-2g: on these holdouts, a coarser summary of the whole half beats a more precise abstraction of its exact shape.

## Block-DFA closure, mxdys' RWL_mod (stage 2f): `blockdfa`

`python3 tools/deciders/blockdfa.py <id|string> [--b B] [--mnc N] [--mod M] [--len1 A] [--len2 B] [--cert FILE]`, tier `blockdfa` (72 rungs), catalogue set `blockdfa` (a per-rung sweep, not yet run on the whole list). Whole-list run: `python3 tools/decide.py --list --tier blockdfa --no-external --out list/decide_blockdfa.tsv` (29 CPU-minutes, about 15 minutes on 2 cores; rows in `list/decide_blockdfa.tsv`).

**What it is.** The deciders called "FAR RWL_mod" / "CTL RWL_mod" in the bbchallenge Stage 3 tables (BB(4,3) wiki page) are mxdys' (busycoq, BB6 branch, `verify/CTL.v`, modules `RWL_mod`, `CTL`, `FAR`; MIT) closed-tape-language deciders whose automaton is *generated* by the RWL_mod rule rather than searched: the tape is cut into blocks of b cells (a block is one symbol), a DFA reads a half tape from the far blank end towards the head, and its state is a bounded run-length history: a list of runs (block, count capped at `mnc`, count mod `mod`), of which the `len1` most recent and the `len2` oldest are kept. A configuration is abstracted to (macro state, head block, left DFA state, right DFA state), the same generator on both sides. The set of abstract tuples must be closed under the macro step; moving the head enumerates the unknown block coming back under it through *inverse* DFA transitions. No tuple may read a halting transition.

**Why this is different from what we had.**
* `repwl3` / `repwl` keep every half tape explicitly as a list of block words with exponents; each abstract configuration is a whole picture of the tape, and the search dies when half tapes keep acquiring new shapes (growing counters, nested sweeps: the sqrt-width machines). `blockdfa` keeps only a *bounded summary* of each half (the newest runs, the oldest runs, capped counts, counts mod m) and forgets the middle; the left and right summaries are decoupled (a product), so halves of unbounded and irregular length are fine. Mod counters carry parity and period information that a capped count cannot.
* FAR (SAT) searches arbitrary automata of at most a handful of states; the generated automaton here has hundreds to tens of thousands of states with a fixed structure (run-length histories), a family a small SAT-found automaton cannot express, found without any search at all (parameters only).
* MITM-WFAR adds integer weights to small automata; `blockdfa` adds history, counts and moduli to large ones and works on blocks. n-gram CPS records which local windows occur; `blockdfa` records runs with counts and the position relative to both ends.
* The price: a fixed shape of language (run-length histories); nothing that depends on the middle of the tape can be proved, and the state and tuple counts are large (certificates up to 140 kB compressed).

**Soundness argument (what is different from the Coq version).** mxdys tabulates DFA states lazily. A closure that enumerates predecessors only among tabulated edges is sound only if those edges are the ones a real run can use: the block under the head was put there by an earlier move that traversed exactly one tabulated edge (right moves traverse left-automaton edges, left moves right-automaton edges, the initial blanks the loops at the start state). Our certificate stores these edges explicitly; `blockdfa_check.py` takes two partial transition tables (any deterministic tables, the generator is not used), requires the blank loops, the start tuple, closure under both move types over *all tabulated inverse edges*, and no halting block. The full argument is in its docstring. Two earlier formulations were tried and abandoned (see `blockdfa.py`): a one-automaton FAR form with the reversed NFA (ends in NO_PREIMAGE: over-approximated tuples have no right-hand predecessor) and completing the DFA over the whole block table (state explosion, 0 of 12 published rows).

**Tests (`tests/blockdfa_test.py`, 9 checks, about 20 s; contract: 43 checks).**
1. 54 rows of mxdys' published RWL_mod proofs (`tests/data/mxdys_rwlmod_sample.txt`, MIT, BB(6) machines, block size 2..8) are all proved by our search with his parameters; every certificate is accepted by the checker. A separate run on 12 random published rows (block sizes up to 20, history 16) proved 11; the 12th hit our tuple cap.
2. The generator and `limit_length` agree with the definitions in `CTL.v` on hand-computed cases.
3. 240 random machines (2x6 and 5x2; 23 halt within 1e5 steps): all 217 certificates found are accepted; no halting machine is proved.
4. Semantics: along simulated runs (27,501 block crossings of proved machines, 5,244 of published ones) the real configuration is always covered by a listed tuple computed through the tabulated edges.
5. 60 transplants onto halting mutants: none accepted.
6. Deleting any single tuple of a small certificate is caught; extra edges that create unmet obligations are rejected.
Contract corruptions the checker must reject: start tuple, a reachable tuple, either blank loop, a left edge, an edge with two targets, emptied right table, blank block, truncated table, block size, out-of-range state, halting cell, empty tuple set, certificate used for another machine. Negative controls: with modulus 1, history 2 or block size 1 the same BB(6) machine is not proved.
Not done: no differential run against the Coq checker (it needs Rocq); the evidence is the published parameters and the independent checker.

**Result on the list: 41 machines, 34 new.** Run with the tier above (72 rungs: b = 1, 2, 4, 6, 8, 12; (count cap, modulus) in (2,1), (2,2), (3,2), (2,3); history (2,1), (3,1), (8,0); 40,000 states, 60,000 tuples, 3 s per rung). Proved: 500000, 500001, 500038 (re-proved), 500006, 500019, 500020, 500021, 500028, 500050, 500082, 500097, 500124, 500133, 500142, 500181, 500209, 500239, 500240, 500260, 500272, 500275, 500303, 500307, 500322, 500340, 500349, 500354, 500360, 500364, 500371, 500377, 500394, 500415, 500445, 500449, 500462, 500483 and others already proved. Rungs that did it: (b, cap, mod, len1+len2) = (2,2,1,2+1) 10 machines, (1,2,2,2+1) 9, (2,2,2,2+1) 3, (1,2,2,8+0) 3, (1,2,2,3+1) 3, (2,2,2,3+1) 3, the rest one or two each (b up to 4). **500006**, the sqrt-width holdout open until now, is one of them (b = 2, cap 2, mod 2, history 3+1: 346 states, 15,567 tuples, 14 blocks). Every one of the 34 new machines was also simulated for 1.5 million steps without halting (a sanity check, not evidence). 500010 is proved by `repwl3` but not by this tier (a b = 12, cap 3, mod 2, history 8 rung proves it with 148,507 tuples, above the tier's tuple cap). 500016 and 500022 are not decided; a wider grid (larger b, caps, histories, the tuple cap raised) is the obvious next run.

**Open.** The Coq code also runs the DFA after `simT` simulated steps and has a FAR variant with one automaton; neither is done here. Parameters from mxdys' lists for BB(6) machines with bigger histories (len1 up to 16) need larger caps. A Lean checker for the certificate format would turn these into Lean-grade proofs (D7).

## Backward reasoning, D4 (stage 2h): `backward`

`python3 tools/deciders/backward.py <id> [k]`, tier `backward` (radius 1..6), catalogue set `backward` (radius 1..7; whole-list rows in `list/catalogue_backward.tsv`), tests `tests/backward_test.py` (7 checks) + 27 contract checks. **Result: 0 of 501 list machines at any radius up to 7** (at 7 the cap of 1,000,000 patterns or 10 s was hit on 135 machines). Kept in the pipeline as a cheap, sound rung and as a measured negative.

**What it is.** The mirror image of the forward closed-set deciders. A *pattern* is (state, head symbol, known cells left and right of the head, unknown elsewhere); it stands for every configuration that agrees on its known cells. Start from one pattern per halting transition (every other cell unknown) and close the set under *predecessors*: for each transition (s', r') -> (w, D, s) into the pattern's state whose written cell w does not contradict the cell the head just left, add the pattern of the configuration before that step. Cells further than the radius k from the head are forgotten (the pattern gets more general), so the closure is finite for every k and a larger k is more precise. If no pattern in the closure matches the start configuration (state A, blank tape), no run from the start reads a halting transition. Symbols that no transition writes (and are not blank) cannot occur on a tape, so patterns with them are dropped; a halting cell on such a symbol is unreachable by that argument alone.

**Certificate and checker.** The certificate is the pattern set. `backward_check.py` (written with a different representation, offset -> symbol maps relative to the head, and sharing no code with the search) verifies: every halting pattern is listed; the set is closed under its own computation of predecessors; no pattern matches the start. Argument in the docstring: a run that halts has a last configuration matched by a halting pattern, each earlier configuration of the run is matched by a pattern of the set, down to the start. Proof is by checking a finite set, no search is trusted.

**Compared with the BB(5) "backward reasoning" decider.** That decider works at exact depth: it unfolds predecessors of the halting configurations without forgetting any cell and succeeds when every branch dies within the depth bound. Here the radius cut keeps the set finite but loses exactness; as k grows our closure approaches the exact one, which is infinite for every machine of the list. An exact chain from the halting cell that reaches the blank start would be a halting *witness*; the tests use this the other way round: on machines that halt the start is matched at every radius.

**Tests (`tests/backward_test.py`, 7 checks, about 30 s).**
1. Closure agreement: on 150 random machines (2x6, 3x3, 5x2) the closure computed by the search is accepted by the checker's closure conditions (the start condition switched off), so the two predecessor functions agree.
2. Soundness: of 600 random machines (117 halt within 1e5 steps) 302 are proved, all certificates accepted by the checker, none of the halting machines is proved.
3. Semantics: along the runs of 60 halting machines (462 configurations) every configuration, including the halting one, is matched by a pattern of the closure.
4. Transplant: 129 certificates applied to mutants that halt are all rejected.
5. Monotone in k: 160 checks, no proof lost when the radius is raised.
6. Halting machines leave the start matched at every radius (280 runs).
The contract adds positive controls (two random machines proved at radius 2, not at radius 1), negative controls (halting at once, after 2 steps, 500013) and six corruptions each (start pattern added, halting pattern removed, a derived pattern removed, empty set, bad state id, radius 0).

**Measured on the list (`list/catalogue_backward.tsv`).** 501 machines: 488 have one halting cell, 12 have two, one has three; the symbol argument removes two halting cells of that one machine (the others read symbols that can occur), which does not decide it. Depth of the shortest abstract backward path from a halting cell to the start (breadth-first, first pattern that matches the start): radius 2 reaches it on all 501 machines at depth 4 to 22 (median 8); radius 4 at depth 9 to 200 (median 21); radius 6 on 493 machines at depth 16 to 1,414 (median 45; the other 8 hit the pattern cap). So a larger radius pushes the spurious path deeper without removing it: the abstraction cannot tell a real configuration from one that is consistent only locally. A forward n-gram closure used as a filter (pattern kept only if some forward context agrees with it; n = 2, 3, 4 with radius 2 to 5) removed none of these paths on any list machine (prototype, not kept: it adds a certificate part and a checker without a gain). Forward and backward reachability over the same graph are equivalent, so a gain would need genuinely different abstractions on the two sides.

**What it can do.** On random machines it is not decoration: about 9.5% of 3,000 random 2x6 machines with one or two halting cells are proved (278 at radius 1, 6 more at radius 2 to 4), almost all because the halting cells are hard to enter from a blank tape. Holdouts were selected because the forward deciders fail, and backward reasoning has the same blind spot (the invariant that excludes the halting cells is global).

## Stage 2j (2026-11-09): CTL, block CPS with history, FAR d = 5 at 150k conflicts. 56 -> 74 list machines proved

Three additions, all with independent checkers and contract tests. **18 more list machines are proved (74 of 501 in all)**: 5 by FAR, 13 by block CPS with history. Whole-list rows: `list/decide_far6a.tsv`, `list/decide_bcps_h.tsv`, `list/decide_ctl.tsv`.

### CTL (closed tape language), own decider `ctl` (D5.b)

`python3 tools/deciders/ctl.py <id|string> [--b B] [--offset O] [--cutoff K] [--cert FILE]`, tier `ctl` (b = 1, 2, 3, 4, 6, every offset, cutoff 20 / 100 / 400). Files `ctl.py`, `ctl_check.py`, tests `tests/ctl_test.py`, plug-in `CTL` (40 contract checks).
* **What it is.** The idea of Ligocki's `CTL1.py` (language A* per side), rewritten and extended: the tape is cut into blocks of b cells (offset O: the head starts at position O of block 0); the real machine runs from the blank tape for K block exits; from that configuration a language is closed under the block macro step. Per macro state (state, entry side) three sets of blocks: AL (all blocks left of the head block), AH (the head block), AR (right). Blank is in all three. Closure: a macro step from every head block in AH, successor sets grow as in the docstring of `ctl.py`. No halting block may be reachable. This is CTL1 with a separate head set, so it is at least as precise as CTL1 on the same block cut. Ligocki's CTL2-4 (A*B, AB*, A*BC: extra end symbols) are **not** reimplemented.
* **Checker (`ctl_check.py`).** Independent code: it simulates the REAL machine (no macro machine) to the k-th block exit, rebuilds the start configuration from the real tape, and verifies that configuration lies in the language and that the language is closed under the macro step (its own step code). Argument in the docstring.
* **Tests (`tests/ctl_test.py`, 5 groups, 25 s).** 120 random 2x6 machines (11 halt within 1e5 steps): 109 proved, every certificate accepted, no halter proved; 23,306 real configurations after the cutoff all inside their language; 660 transplants onto halting mutants rejected; 90 single-block deletions from small certificates all rejected (the search returns the least fixed set); 354 certificates at block sizes 2-4 at every offset all accepted. Contract corruptions: cutoff 0, left sets stripped of non-blank blocks, blank block removed, empty table, changed block size, an emptied row.
* **Differential against Ligocki CTL1 (b = 1, cutoff 100, 38 random non-halting machines, pinned commit):** both 8, only ours 30, only CTL1 0. Ligocki's result is a claim; ours is checked.
* **Result on the list: 0 of 501** (tier `ctl`, 48 rungs, 21 s in total). As expected for holdouts: a set-of-blocks language per side cannot express the ordering information these machines need.

### Block CPS with per-block history, `bcps_h` (Ligocki's CPS configuration, D6.a)

`python3 tools/deciders/bcps_h.py <id|string> b n [--hist H] [--lru]`, tier `bcps_h` (b = 1..6, n = 2, 3, history 1 / 2 / LRU 12). Files `bcps_h.py`, `bcps_h_check.py` (uses `macro_ref.py`, shares nothing with the search), tests `tests/bcps_h_test.py`, plug-in `BlockCPSHist` (36 contract checks). Block CPS (`block_cps.py`) with the alphabet of `ngram_cps.py`: a tape symbol is (block, history of the last h (macro state, block read) pairs executed there, fixed or LRU). The augmented machine simulates the original, so its non-halting proves the original's.
* **Tests.** With history 0 it equals `block_cps.py` (same verdict and same context count on 212 proofs); b = 1 agrees with `ngram_cps.py` on proof / no proof for 120 runs (only-ngram 0, only-bcps_h 0); 89 of 100 random machines proved, all certificates accepted, none of the 11 halters proved; 440 transplants onto halting mutants rejected; 28 single n-gram deletions rejected; 45,793 real block exits with all augmented n-grams listed.
* **Result on the list: 16 machines, 13 not proved before** (500012, 500189, 500203, 500232, 500295, 500312, 500315, 500396, 500399, 500456, 500466, 500489, 500496). The rest were already proved (500127, 500281, 500364). 36 rungs, `max_ctx` 200,000, 15 s per rung, under 30 minutes on 2 cores. All 13 were also simulated for 2 million steps without a halt (sanity, not evidence). all 13 use LRU history 12 (b between 1 and 6, n 2 or 3).
* **500012**: previously only a conditional Lean theorem (Partial formal; the two Pell-type rules unproved). Now Proved with basis certificate (b = 1, n = 2, LRU 12, 623 contexts, 181 symbols). `registry.sync` kept basis `lean` when upgrading such a record; fixed (the upgrade branch now sets `certificate`), and the native_decide rule applies only when the basis is `lean`. The Lean theorem stays in the record as supporting, still conditional.

### FAR d = 5 at 150,000 conflicts (D6.a)

Tier `far6a` (one rung: d = 5 separate automata, NFA, 150k conflicts), whole list, about 70 minutes on 2 cores: **26 machines proved, 5 of them new** (500039, 500221, 500222, 500373, 500397; checker-accepted, sanity-simulated 3e6 steps, widths 13-52 so these are bounded-looking machines). The other 21 were already proved. A trial of three more rungs (d = 5 shared, d = 6 split) on 500016, 500022, 500014 gave LIMIT at about 12 s each; tier `far6b` holds them but was **not** run on the list.

### Still open after stage 2j

500016, 500022, 500014 and 424 others (501 - 74 = 427 list machines without a proof; 500013 among them is known to halt after 3,398,524,063 steps). Deciders and extensions not done: see `MIGRATION.md` (D1 stronger bouncer, D5.a upstream run over the whole list, D5.b leftovers below, D6 remainders, D7 Lean/other-language checker, D4 variants).

## Soundness evidence (what stands behind the counts)

* a separate checker per certificate kind (`certcheck.py`, `block_cps_check.py`, `repwl_check.py`, `far_check.py`, `bouncer_check.py`, `wfar_check.py`, `repwl3_check.py`, `blockdfa_check.py`, `repwlmod_check.py`), each with its argument in the docstring; the macro step the checkers use (`macro_ref.py`) is separate code from the search's (`macro.py`) and the two were compared on 1,920 random steps
* `tests/stage2b.py`: no machine that halts within 20,000 steps is proved by any of 7 parameter sets (100 halters); no certificate is accepted for a machine mutated so that it halts (126 mutants, replaced-by-halt and flipped transitions); FAR weights are 1 along simulated runs and a random configuration of weight 1 never reaches weight 0 in one step; the two RepWL normal-form implementations agree on 3,000 random halves; block CPS with b = 1 agrees with n-gram CPS on 240 runs
* `tests/deciders_contract.py`: positive and negative controls (including 500013, which halts after 3,398,524,063 steps) and corruption tests per decider

## Caveats

* A checker is independent code by the same author; none of these proofs is a Lean proof. The README label for them is Proved by a re-checked certificate, as for 500127.
* The FAR family here is defined in `far.py` (forward invariant over Boolean matrices) rather than copied from the literature; the wiki pages for FAR and WFAR give no formal definition, so it was derived and proved sound from scratch. Its relation to the BB(5) FAR/WFAR verifiers (Coq-BB5) is not established.
* The list may already be partly decided elsewhere (gap G11 in `MIGRATION.md`): a proof here does not mean the machine was open in the community.

## Stage 2l (2026-11-11): D6 remainder, FAR / block CPS with history / blockdfa at higher parameters. 115 -> 124 list machines proved (9 new)

Run on the 386 list machines that had no proof (2 cores, no recording until the end; raw rows `list/decide_far6b.tsv`, `list/decide_bcps_h2.tsv`). Every new proof was accepted by its independent checker, sanity-simulated 3e8 steps without a halt (a check, not evidence), and recorded through `registry.sync`.

| Sweep (tier) | Rungs per machine | Result | Time |
|---|---|---|---|
| `far6b`: FAR d = 5 shared and d = 6 split, NFA, 150k conflicts | 2 | **1 new: 500168** (d = 6 split). 768 LIMIT, 3 NO_AUTOMATON (500163, 500274, 500372: d = 5 shared has no automaton, i.e. UNSAT) | ~65 min |
| `bcps_h2`: block CPS with history, b in {6, 7, 8, 10, 12} x n in {2, 3} x history (1, 2, LRU 12), 30 s, 400k contexts | 30 | **8 new: 500343 (b7 LRU), 500497 (b8 LRU), 500051, 500160 (b10 n3 h1), 500241, 500376, 500393 (b10 n3 LRU), 500317 (b12 n3 h1)**. All n = 3 | ~60 min |
| `far6c` (600k conflicts: d = 5 split, d = 6 shared, d = 6 split) | 3 | only 500016, 500022, 500014 tried: all LIMIT, 42 to 69 s each | 9 min |
| bcps_h n = 4 (b 4 / 6 / 8, 3M contexts) on 500016, 500022 | 3 | 500016 LIMIT (about 25 s); 500022 reaches a halting context in the abstraction | 1 min |
| `blockdfa` with b in {12, 24}, 2M states / 3M tuples, and b in {2, 4} on 500016, 500022 | 4 each | all LIMIT or HALT_REACHABLE_IN_ABSTRACTION. 500016: 2M states in about 30 s (a million distinct blocks, so the closure is not finite-state at this generator); 500022 reaches a halting cell | 4 min |

New proofs: **500168, 500343, 500497, 500051, 500160, 500241, 500317, 500376, 500393.**

**Checker limit found and fixed.** The sweep exposed 21 `CERTIFICATE_REJECTED` rows on 6 machines (500051, 500160, 500241, 500317, 500376, 500393): the decider's closure at b = 10 / 12 was rejected by `bcps_h_check-1` with "bad parameters" because it capped b at 8. `macro_ref.macro_step` does not depend on b, so the cap was only a conservative limit; it is now 16 (`bcps_h_check-2`) and the six certificates are accepted. New test `bcps_h large blocks` (tests/bcps_h_test.py): two b > 8 certificates accepted, a b = 17 claim and a transplant onto another list machine rejected, 15 single n-gram deletions rejected. Lesson: a decider parameter range wider than its checker's silently drops proofs; a decider must not accept rungs the checker refuses.

**What did not work.** FAR d = 5 shared and d = 6 add one machine in 386 (the cap is not the main limit any more: raising to 600k conflicts on the three open machines gave nothing). No d >= 5 FAR proof was ever found on machines whose width grows (500168 has width about 35). Block CPS n = 2 never closed where n = 3 did not. 500016 and 500022 are untouched by every variant tried so far.

**Tests.** `python3 tests/run.py` after the stage: `python3 tests/run.py`: 694 checks, 0 failed (693 before, plus the large-block test); `registry.py validate`: 139 records, 0 errors. Caveat as before: same-author Python checkers, not Lean.

## Stage 2m: Ligocki's Enumerate / Macro_Simulator pipeline over all 377 unproved machines (D5.a complete)

Upstream `sligocki/busy-beaver` at 62f9c36e (2026-11-11: limited rules on by default, rule lookup per state, `ExpressionTooComplex` unknown reason), Python 3.14 in its own venv (`uv`), driver `tools/run_upstream.py` (options from `Enumerate.get_options(2, 6, ...)`, i.e. the options the real tool uses: reverse-engineer, block-size search, CTL2, accelerated simulator + prover). Table: `list/enumerate_d5a_full.tsv`.

| config (10 s per machine) | what it changes | decided of 377 |
|---|---|---|
| `default` | Enumerate defaults (no recursive rules) | 1 (halt: 500033) |
| `rec` | `--recursive` (meta rules) | 0 |
| `rec_exp` | `--recursive --exp-linear-rules` | 0 |
| `rec_b8` | `--recursive`, block size search up to 8 | 0 |

**No machine gets a non-halting claim from any config**: every run ends `over_time` (about 82%) or `over_tape` (about 18%). Rules were proved for 99 machines (levels: 98 with level-1 rules only, 3 with level 2: 500238, 500370, 500381); most rules (30, 19, 12 ...) come on 500431, 500480, 500060. Recursive rules and exp-linear rules add rules on only 16 machines; none reach a decision. So the stronger prover does not decide any list machine, and nothing here can be labelled Proved or even Claimed non-halting.

**New halting machine: 500033** halts after exactly 10,708,158,348 steps (state A reading 5, head -1,190, 8,233 non-zero cells, span -1,200..7,034). Ligocki's `default` run reported it in 2.5 s (accelerated); `tools/fast.c` and a separately written C simulator agree exactly (about 1 minute each). Recorded as Halts (`machines/500033`, slow test in `tests/run.py --slow`). The `--recursive` configs did *not* reach the halt within 10 s (15 s earlier run, same): the recursive prover slows this machine, so `default` matters as well as `rec`.

**Integration.** `ligocki_macro` plugin (claim decider, `external.run_macro`, pinned commit and own venv; reports `UNAVAILABLE` without `uv`) and tier `macro` in `decide.py` (`rec`, `rec_exp`, `rec_b8`, `rec_nolim`, 10 s each). A reported halt comes back as `HALT_REPORTED`: a lead to confirm with a plain simulator, never a result. Contract tests: 471 checks, 0 failed.

**Limits.** 10 s per run is short (the upstream tool normally runs minutes); upstream gives no certificate, so even a future `INF_PROOF_SYSTEM` would be a Claim until a rule-set checker exists (the `ruleset` checker is the natural target: upstream rules would need conversion to lemmas with hints).

### Stage 2n (2026-11-12): rule-set sweep over all unproved machines; where exponential / nested counters stop the current decider
No decider code changed; no new proof. New tool `tools/ruleset_sweep.py` (parallel, failure taxonomy) and table `list/ruleset_sweep_2n.tsv` (375 unproved, non-halting-record machines, `ruleset` at 20 s each, 0 proofs). Classes: `no_family` 283 (no left-edge family from the bouncer, so the search has no S(n)), `time_limit` 75, `derivation_failed` 17. The **92 machines in the last two classes have a bouncer-shaped family S(n)** and are the working set for the extension (ids in the tsv). Halting machines 500013 and 500033 are DECIDED (status Halts) and are not part of the open set; they are excluded from the sweep by the record filter.

Why the 75 time-limit cases stall (traced on 500004 and 500002): the symbolic derivation of S(n) -> S(n+1) never repeats a shape with constant exponent changes; the tape left behind between sub-phases is a word that changes from phase to phase (500004: after peeling one `111151` block the left holds `3 1 1 5 5 1 1 1 1 3 1 3 ...`, a counter word of growing length). Lemmas of the current kind (whole tape, exponent parameters only) cannot name it. Needed, in order: (a) lemmas whose lhs/rhs carry a word variable (counter string) and an opaque tail; (b) matching of a configuration against a lemma lhs with solved parameters (the current hints are explicit); (c) lemmas applied twice (Hanoi); (d) exponent atoms 2^x. 500042 (edge tapes `1^n 3 2`, counter over 3/5 words, left-edge event times about doubling every two events) is the same class. The checker would need: word parameters with equality of words as the only operation (sound with exactly the same exact-simulation argument), and a size measure for the induction.


## Stage 2o / 2p: accelerators for k symbols (`accel_k`, claim only)
`tools/acck.cpp` (one file, any alphabet): block macro machine with run-length tapes and chain steps, phase alignment, direct blocks (b > 0, up to 23 cells) or hashlife nodes (b < 0, 2^(-b) cells), exact in-engine non-halt reasoning (inner block loop below the exact bound, run-away over blank tape, exact edge repeat), and longitudinal polynomial extrapolation (status 7 = estimate). Plug-in `accel_k` (kind claim, never Proved), tier `accelk`; `tools/jitk.py` is the machine-specific plain C used to confirm halts (7e8 steps/s); `tools/plaink.c` is the plain reference at an exact step count (validation: tape, state and head identical to `acck --dump`). Runs: `tools/accel_run_k.py` (stage 2o, direct blocks, 4 s), `tools/accel_run_k2.py` (stage 2p, budgeted tournament with hashlife); data in `list/accel/`. Findings: nine new halting machines (see `RESULTS.md`, `docs/STAGE_2P_PROGRESS.md`); no new proof. The study these tools derive from is stored in the project as `claude/reference/ACCELERATOR_STUDY_CONTEXT_3.md`.


## Stage 2r: busycoq RWLAcc port (`rwlacc`, claim only)
`tools/deciders/rwlacc.py`: Python port of busycoq `RWLAcc.v` for any alphabet (macro machine over blocks of `bsz` cells, run-length sides with counts affine in two parameters, Brent-style loop detection, generalisation and acceleration). Claim kind: the Coq original is verified, the port is not; the induction step of every claim is replayed on the real machine. Sweep over the 362 undecided machines (`tools/rwlacc_sweep.py`, `list/rwlacc_sweep_2r.tsv`): block sizes 1, 2, 3, 4, 5, 6, 8 at 3 s, plus 45 s on 24 machines: **0 claims** (2,466 time-outs, 116 "macro step undefined"). Details, the catalogue of busycoq's other deciders and the failed attempt to build Coq 8.20: `docs/STAGE_2R_PROGRESS.md`.
