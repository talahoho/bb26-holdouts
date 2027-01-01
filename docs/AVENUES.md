# Avenues of exploration

Ordered roughly by expected return. None of these is a result.

## New provers (the sqrt and log classes need them)
0d. (2026-12-31) The bdfa6 sweep (late start) took 1,440 (0.53%). Left: the late start in other provers that hard-code the blank start (farx/FAR, two-sided bdfa closures, RepWL, CPS, rule sets), starting at a chosen event rather than a step count (a new tape record, a turn), tags computed from a later time, larger caps on its survivors, and a further setting search seeded from the bdfa6 winners.
0e. (2027-01-01) The ind sweep (loop rules plus a one-exponent round map) took 148 halters and 1,066 proofs. Left: round maps with two or more large exponents, unbounded tape-word families (counters), non-linear rules, and exact step counts for its 146 certified halters.
0c. (2026-12-30) The bdfa5 sweep (exact window in the history, new search) took 1,899 (0.69%). The yield of this closure with generated histories is falling fast (bdfa4 2.31%). Left: DFAs that are not history-generated (learned, SAT-chosen, FAR-style enumeration over decorated block symbols), two exact sides with a cut point, and a second setting search seeded from the bdfa5 winners (neighbours of proved machines are much easier than random survivors). A pair grammar over the block string and a product with a random DFA gained little in pilots.
0b. (2026-12-29) The bdfa4 sweep (one exact side) took 6,481. Left: a broad new setting search for this closure (only about 750 settings were screened, against 7,000 for bdfa3), large caps on its survivors, the same closure with a DFA that is not history-generated (learned, SAT-chosen, or FAR-style enumeration over block symbols), and two exact sides with a cut point.
0a. (2026-12-29) The bdfa3 sweep took register time-stamps (7,578). Left: ladder rungs 61-72 and large caps (small), stamps as symbols for FAR / SAT search, and stamps combined with a different history automaton (learned or SAT-chosen rather than run-length).
0. (2026-12-28) The bdfa2 sweep took the crossing-counter and side-parity tags (11.3% more). Left to try: these tags as symbols for FAR / SAT search, other history automata (the checker accepts any), tags that read neighbouring blocks, and rungs 71-80 of the design run (about 0.2% for 5.8 core-h). Another plain parameter search is unlikely to add much.
1. **Counter-aware prover for nested odometers**: two-level rules such as `A^m B^p -> C^m D^(p+m)` with proved inductive steps, a rule inference step and a checker. This is the main gap: 169,483 sqrt machines were hit by only a 0.05% side effect.
2. Extend rule-set induction: word variables and opaque tails (counter strings), matching a configuration against a lemma with solved parameters, lemmas applied twice (Hanoi-style), exponents containing 2^x.
3. **busycoq `Inductive` / `UBRRBA`** run natively (`Inductive_inf.v`, any alphabet). Needs Coq 8.20 with a native OCaml build, which failed in the sandbox; try elsewhere. UBRRBA can also prove halting.
4. A C++ core for `rwlacc` (big-integer counts, 1e8 macro steps, block sizes up to 30). The Python port reached under 1% of busycoq's budget.

## More from what already works
5. farx further settings: d7 mirrored seed 3 at 20k conflicts is registered as `f7m` in `sweeps/farx2_sweep/sweep.py` (about 0.2-0.3% expected). Then other seeds and d.
6. farx at larger budgets on the 1e10-1e14 reach pocket.
7. Rule-set induction with a 20 s cap on the 55,578 cbrt survivors (about 1% more in a pilot).
8. FAR variants not tried: FAR over block symbols (b = 2..4), SAT-chosen weighted FAR beyond the (+1,-1) pair, incremental solving across d, seeding states from the simulated tape.
9. WFAR as a whole-list sweep at larger n (only n = 8 piloted); needs a faster search.

## Halters
0. (2026-12-24) bmmc sweep follow-ups: the same memo with larger window / block 6 phase 3 to catch halters it missed (budget-0 survivors 53,838; block table full 1,747 with a bigger table), and a pass over the pruned machines (301,489) with a lower prune threshold.
10. More fresh hashlife parameters over the whole list, especially around root levels 5-9 and 15 with new offsets.
11. `hl3` (free tree shape) has never been run on this list. Earlier tests: no net gain over `hl2`, but a different set of machines reached far.
12. Long single-machine Cascade runs on the narrow-tape set (about 24,500 machines).
13. Hybrid engine: hashlife whose leaves are Cascade windows.
14. Independent confirmation of the halters above 5e10 steps from the earlier hunts (the bmm halters are already confirmed by a second engine).
16. **bmm follow-ups** (`sweeps/bmm_sweep/README.md`): 128,618 machines stopped on the 32,768-block table limit, 15,288 on the 2e6-steps-in-a-block limit and 219,466 on the 17M-step budget. Try a larger block table, other block sizes (pilot: 20-24 cells hit most), and combine with hashlife (they reach different machines). The four machines that bmm saw run away over blank tape (149809, 161372, 211174, 286035) were certified on 2026-12-12 (`data/runaway_certificates.tsv`). The updated bmm also reports in-place and translated cycles (statuses 6, 7), which the sweep itself did not look for: a re-run of the sweep (or of a cheaper pass of `bmm batch` / `tools/cyc.c batch`) would measure how many such machines the list holds.
15. Families: 22 of one batch of 123 halting counts were within 0.1% of a power of two and several counts are shared between machines. Cluster near-identical machines and transfer arguments or configurations between them.

## Trust and understanding
16. A non-Python (Lean or Coq) checker for FAR certificates: they are Boolean matrices and inequalities, the cheapest format to port.
17. Classify what the proved long-running machines do (bouncer, counter) to aim the next decider.
18. A cheap classifier that predicts which decider and parameters will work, from tape-growth class, reach and halting cell (multiple undefined cells: 13.6% FAR-proved against 2.6% overall).
