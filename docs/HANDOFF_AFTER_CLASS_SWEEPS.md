# Handoff after the whole-list sweeps of 2026-12-08..10 (adds to sweeps/README.md)

Status: 365,301 of 389,503 undecided (313 halters, 23,889 proved by certificate; table in sweeps/README.md). New in this round: 4,089 rule-set proofs (sweep 1) and 1,956 farx d8 mirrored proofs (sweep 2), all checker-accepted, none rejected, no overlaps.
Sweep compute: 18.8 + 51.5 = 70.3 core-hours (about 10 h and 25 h of 2-core wall, in pieces), 6,045 proofs, 86 proofs per core-hour overall; triage and pilots about 3 core-hours more.

## Triage that chose the sweeps (600 to 3,000 random undecided machines)
* Tape growth classes (width exponent from simulation, `sweeps/data/growth_class_389503.tsv.gz`): sqrt 44% (169,483), log 38% (142,198), cbrt 16% (59,665). Earlier farx proofs were 95% log class.
* Whole-list yields per decider, random 400 to 600 machines each: rule-set induction 1.5% (cbrt class only); farx d8 mirrored 0.33% (full sweep 0.53%); farx d6/d7 mirrored, d5 at 30k conflicts, farx with a simulation prefix (start at the configuration after T = 1e4 or 1e6 steps; soundly checkable by re-simulation, not kept): 0.0-0.17%; C++ n-gram CPS with history n = 2..4 (new, `tools/ngc_ngram_cps.cpp`, certificate layout follows certcheck.py but was never exercised because it proved nothing; not used in a sweep), block-DFA, block CPS, bcps_h, RepWL, RepWL-mod, CTL, backward, WFAR n = 8: 0.
* Rule-set induction: proofs finish in under 0.13 s (95%); a 1 s cap keeps 98% of them. It only fires where left-edge tapes have a stable periodic-run shape with affine exponents. Relaxing the front end (window 4, min copies 2, period 16, more strides, 3M-step budget) added 0 or 1 proof per 591 survivors.
* Why most of the rest is hard: sqrt and log class tapes are multi-level odometers (for example `(305)^k` blocks whose counts carry into deeper blocks); no stable family S(n) exists, and FAR d <= 8 does not close either.

## Open
1. The 169,483 sqrt machines were hit only by a 0.05% side effect. They need a counter-aware prover (nested counters with carries): a two-parameter rule system with a rule-set checker (D1 extension in MIGRATION.md), or FAR/CTL with much larger automata found by a non-SAT generator (blockdfa-style, but its small grids proved nothing on a random sample).
2. 55,578 cbrt survivors: the rule-set decider with 20 s cap proved about 1% more than the 1 s cap in a pilot; a 20 s sweep on survivors costs about 2 s each.
3. farx more settings: d7 mirrored seed 3 with 20k conflicts is registered as setting `f7m` in `farx2_sweep/sweep.py` (about 0.2-0.3% expected on survivors).
4. Registration of the 24,000 FAR/rule-set/farx2 proofs in `machines/*/result.json` and Lean proofs: not done.

## Operations
* `sweeps/run_queue.sh` resumes everything. The sandbox kills jobs between sessions and restarts every 4 to 10 hours; chunk files are small and atomic.
* Repo: the 177 'farx sweep checkpoint' commits on main were squashed (tree identical); the former main is on branch `archive/main-before-cleanup-2026-12-08`. The proxy used here refuses tag pushes and branch deletion, so the merged branches decider-expansion, stage2-deciders, stage3, update-main, farx-sweep and sweeps-collation still exist on GitHub; delete them in the GitHub UI (all are ancestors of `archive/main-before-cleanup-2026-12-08`). Commit policy for sweeps from now on: one commit per finished sweep, no per-chunk checkpoints.
