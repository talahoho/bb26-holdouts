# Lessons

Standing lessons (by topic) come first. Dated sections follow, oldest first: add a new one at the end. A later section overrides an earlier one where they disagree.

## What decides machines on this list (measured to 2026-12-10, before the bdfa sweeps)

| Method | Yield on its input | Proofs per core-hour | Where it works |
|---|---|---|---|
| Rule-set induction, 1 s cap | 1.10% | 217 | cbrt-growth class (6.9% of it); almost nothing else |
| farx d6/d7 (one start state per automaton, Kissat) | 2.0% | 87 | mostly log growth |
| farx d8 mirrored, other seed | 0.53% | 38 | log growth (1.31%) |
| FAR Python + Glucose | 2.6% | 19 | reach 1e10-1e14 best |

* Growth classes of the 389,503: sqrt 44% (169,483), log 38% (142,198), cbrt 16% (59,665). **The sqrt class is essentially untouched.**
* Why the rest is hard: sqrt and log tapes are multi-level odometers (blocks such as `(305)^k` whose counts carry into deeper blocks). No stable one-parameter family S(n) exists, and FAR with d <= 8 does not close.
* Zero proofs on random survivors: block-DFA, block CPS, block CPS with history, n-gram CPS with history, RepWL, RepWL-mod, CTL, backward reasoning, WFAR n = 8. The community had already run most of these families, so what is left resists them.
* Zero or near zero for FAR shapes: shared automaton, deterministic automata, d = 2, farx with a simulation prefix (start after 1e4 or 1e6 steps).

## FAR specifically

* Separate left and right NFAs are the only productive shape.
* One start state per automaton (`a0=1`) was the single biggest gain (about 2x proofs at equal conflicts).
* Kissat beat CaDiCaL and Glucose; stable mode without inprocessing is faster at equal yield. Symmetry breaking lost proofs.
* Different d, seed and mirroring find **different** proofs: the union over settings beats any single run.
* Success tracks hashlife reach: 2-5% of survivors at 1e10-1e14 per stage against under 1% below 1e10, and nothing at 1e14 and over in farx.
* Budget by conflicts, not time, so runs reproduce after restarts.

## Halt hunting

* Never run one hashlife configuration. Reach, and even whether the halt is found, changes by orders of magnitude with root level and start offset. Many short runs beat one long one.
* New configurations on the whole list keep finding halters (148 -> 271 -> 313). Low root levels (5-12) are best; level 5 found most of the last 42. Levels 15 and over are poor.
* Single configurations miss 15-35% of known halters.
* Keep the start off a node boundary; let the root grow on demand.
* Reach versus time is heavy-tailed: a machine can sit still for seconds and then jump by 12 orders. Do not extrapolate.
* High reach is not closeness to a halt: the very highest belong to machines whose tape grows without bound.
* Cascade (head-centred window memo) is the cheap independent second engine for narrow tapes. Payoff is exponential in window radius; it is useless on wide tapes and bouncers.
* About 24,500 machines stay within a narrow window (45 cells or fewer) for 1e8+ steps: counter-like registers where hashlife and large-window Cascade work well.

## Method

* Pilot on 400-2,000 random survivors before any sweep; compare proofs per core-hour. Differences under about 2x on single-digit counts are noise, and pilots have both over- and under-estimated (farx: 2.8% pilot, 2.0% real; farx d8: 0.33% pilot, 0.53% real).
* One setting over the whole undecided list, no class filtering, then look at yields by class afterwards.
* A 1 s cap kept 98% of rule-set proofs and cut cost tenfold: measure the time-to-proof distribution.
* A decider parameter range wider than its checker's silently drops proofs. Keep every tier rung inside what the checker accepts.
* A checker path that no positive test exercises is a soundness liability: remove it.
* A bounded run without a halt is not evidence of non-halting (one machine here halts at 3,398,524,063 after a clean 3e9-step run).
* Never type machine strings: one wrong transition once produced a clean proof about the wrong machine.

## Operations

* The cloud sandbox only keeps jobs alive while a session is active and restarts every 4-10 hours: small atomic chunks, a driver that skips finished ones, a frozen shuffled input list.
* One commit per finished sweep; no per-chunk checkpoint commits.
* The git proxy refuses tag pushes and branch deletion.

## bmm sweep (2026-12-11): halting sweeps

* A cheap macro engine run over the whole list found 1,922 halters (0.5% of the undecided list) in 6.6 core-hours after hashlife hunts had found 313: the earlier engines left a large pool of halters of 1e8-1e13 steps behind. Measure each engine on the known halters before choosing one (bmm re-finds 73 of 322, hashlife with a fixed call budget about half, and they overlap only partly).
* Use work budgets (macro steps, hashlife calls), not seconds, so a sweep is reproducible.
* A pilot hit on a target machine is not a result; only the single full-list run is counted. The working list counts whole-list sweep results only.

## Cyclers, translated cyclers and run-aways: where they can still be (2026-12-12)

Thesis: if the detectors are correct, no machine on this list has one of these behaviours inside the reach of a direct simulation. Whatever remains must start later and can only be reached by accelerators, whose detection depends on their settings.

* **Direct simulation.** `tools/cyc.c` recognises a run-away, an in-place cycle or a translated cycle (Lin recurrence) after a delay of a small constant factor of onset + period (Brent-style checkpoints at doubling counts; about 4x is the working figure, not proved here). A direct run of N steps therefore catches behaviour whose onset + period is up to about N/4, so a 1e8-step run covers onset + period up to roughly 2.5e7. Limits: the saved tape copy is capped at 16.7M cells, and a translated cycle is found only if its first recurrence falls inside the budget.
* **Evidence for the list being clear of these at about 1e8 steps.** The smallest halter on the list halts at 137,761,875 steps and none below 1e8, which suggests the list was screened by direct simulation to about 1e8 steps. How the list was built is not documented in this repo, and neither is what cycle detection that screen had, so this is an inference. Direct checks with `cyc`: 800 random undecided machines run to 1e8 steps (none flagged) and 3,000 to 2e6 (none flagged). A sample cannot exclude a rare machine (zero of 800 only bounds the rate to under about 0.4% at 95%).
* **Amendment: the thesis is about onset, not about existence.** Nothing bounds the onset of these behaviours. The four run-aways found by the bmm sweep (149809, 161372, 211174, 286035) start at about 1.7e8, 1.6e8, 3.1e10 and 5.2e11 steps: past the direct reach, so a direct run to 1e8 steps shows nothing, yet they are run-aways. The expectation is therefore: none starting below the direct reach, but late starters possible, and only an accelerator can see them.
* **Accelerators detect with different strength, and a miss is not evidence.** A run that ends on a limit says nothing about these behaviours.
  * `hl2` (hashlife): in-place cycles anywhere (exact node repeat inside a node call); run-aways and translated cycles only at root exits (the head leaving the root), and a translated cycle only if its body fits 1,024 cells and its recurrence 200,000 window steps (args 8, 9).
  * `bmm`: run-aways at every blank frontier; in-place cycles when both run stacks stay within 32,768 runs; translated cycles at the 1st, 2nd, 4th, ... blank frontier per direction, window 512 cells, 50,000 steps (`BMM_LINW`, `BMM_LINSTEPS`). A run that stops on the block-table limit (status 2) or the in-block step limit (status 4), or uses its macro budget (status 0), has not ruled anything out. The 2026-12-11 sweep ran the old build, which detected only run-aways (status 5): in-place and translated cycles were not looked for on the whole list.
  * Not yet checked, no detection added: `acck`, `casc`, `hl3`, `jitk`/`jitck`, `brent.c` (exact in-place cycles only, 8,192-cell region), `fast.c`. TBD.
* Consequence for future sweeps: a pass of `cyc batch` or the new `bmm batch` over the list measures the in-place and translated cases directly; an accelerator result of "no cycle found" should be read together with its detection limits above.

## cascr sweep (2026-12-21)

* After hlw, bmm and the hashlife hunts, a fixed-radius Cascade run (radius 8, 1 s) still found 525 new halters (0.146%), none known; 93% of them at 1e8-1e10 steps, which plain simulation then reproduces in seconds. Halters of 1e8-1e10 steps are far from exhausted; a 1 s cheap engine pays at about 5 per core-hour.
* Different Cascade radii find different halters (8, 10, 14: 5, 4, 3 of 2,000, 8 distinct), so further sweeps with radius 6, 10, 12 or 14 are likely to add halters; the tournament is worse than any fixed radius.
* bmm solved the 7 longest cascr halters (1e12-7e13 steps) once its block size and phase were tuned per machine at 3e7-3e8 macro steps and the macro budget sized to 1.6x the target over the measured reach rate; the fixed 17M-macro sweep setting could never reach them. Reach per macro step can slow later, so size by a second measurement.
* Pilot yield (0.25%) overstated the sweep (0.146%): small samples again.
* Containers restart every few hours and kill background jobs: chunked drivers need a restart loop in the polling command.

## bmmc sweep (2026-12-24)

* The sqrt-class long halters (about 3.5e8 block-macro steps whatever the block size: one long periodic run swept back and forth, a counter at one end) are the one place a macro-step memo pays: a window of the top 3 runs per stack with symbolic counts collapses a sub-round to one entry (55x on 299234). Plain `bmm` needed 3-4 s per such machine; with memo + prune the whole list costs 17 core-h.
* Validation caught a real bug (190/300 random machines differed between memo and plain): a push-merge check made before the pop when the head reverses. Always compare memo-on with memo-off on exact steps and a configuration hash over random machines and several block sizes before trusting a sweep.
* Prune by structure, not by time: the largest run count at 2^20 macro steps (< 5000) separates the sqrt family from the log-type machines (which would need 1e8-1e9 macro steps for 1 halter in 25).
* Budget beyond 4e8 macro steps: 1% of survivors at 17 decisions/core-h; not worth it.
* Verification of very long runs (1e13-1e16 steps): hashlife and Cascade engines fail within minutes; a second, simple block-macro implementation with another block size and phase is cheap (3-60 s per machine) and reaches every one of them. The same engine, stopped at exactly step t, makes the translated-cycle certificates (t up to 2.3e14) checkable; earlier they stayed CONDITIONAL.
* Container restarts killed several long jobs: every driver must be resumable, and a long checker run should write results as it goes (`python3 -u`).

## bdfa sweep (2026-12-26): tags turn block-DFA from zero into the largest non-halting source

* Plain RWL_mod histories prove almost nothing on survivors. Tagging each written block with its last two writing states and a visit count mod 3 proves about 9% of them (31,827; 21% of the log class), in 7.9 core-h. Decorating the machine is sound for any tag function, and the checker is the old closure check over a bigger alphabet.
* Proofs are small (median 505 states): use small caps and many settings rather than large caps.
* The old "zero proofs on random survivors" was true of the generators tried, not of the method. When a certificate format is more general than its generator, vary the generator.

## bdfa2 sweep (2026-12-28): what to put in the tag matters more than how much

* A second bdfa sweep found 11.3% of the survivors of the first (36,871 in 4.6 core-h). The old settings were exhausted (ordinary mutations: 4 proofs in 4,000); new *kinds* of information were not.
* Count visits where the head crosses a block, not every visit (147 against 4 in the same screen). Keep the tag when nothing changes.
* Parity of the number of each symbol on each side of the head, carried in the history state, is the other large gain. It needs no checker change: history state only chooses the automata, the checker reads the edge tables.
* Block size 1 suffices for 98% of the new proofs. Proofs are small (median 271 states) and the cheapest rung proves 2.7% in 0.1 ms per machine.
* Screen one new feature at a time against a control of ordinary mutations, then search combinations. The search levelled off near 11.7%; a new feature class is needed for more.
* A 94% pilot yield was a lookup-key collision in the engine. Treat any jump as a bug until the independent checker accepts a random sample of certificates.
* A cleanup that left one old history update in place cancelled it (XOR twice). Compare the frozen engine's output with the pilot engine's before sweeping.

## bdfa3 sweep (2026-12-29): time-stamp the blocks with a whole-tape quantity

* 7,578 proofs (2.63%) on the bdfa2 survivors in 2.4 core-h. The new ingredient: the tag stores the head register, and the register holds a quantity of the whole tape (mostly the parity of each symbol). Removing either part of the best setting took it from 47 pilot proofs to 0.
* Ablate a lucky setting at once: the first hit looked like "cross-side parity helps the histories", and the ablation showed the histories' parities were irrelevant.
* Other clocks (turn counts, fresh cells, one-side parities) reach the same machines or fewer. The family looks near saturation on run-length histories: 360 further stamp variants on 3,851 ladder survivors added 0.
* The ladder was still adding about 350 proofs per 10 rungs where it was cut.
* Keep tool waits short and jobs resumable: the session paused several times and design had to be cut short near the usage limit.

## bdfa4 sweep (2026-12-29): keep one side exact

* 6,481 proofs (2.31%) on the bdfa3 survivors in 4.3 core-h. Replacing one side's history DFA by an exact pushdown stack (post* saturation) worked on the first untuned try: 34 proofs on 4,000 machines the full bdfa3 ladder left, with the same tags.
* A change of the closure itself paid more than more features in the tag. When a ladder saturates, ask which abstraction is shared by all its settings.
* Small caps are far the best value (a `T=8000` rung proves about 1% at under 0.5 ms per machine). Screen at large caps, then re-measure the best settings at small ones.
* Check that the checker implements every key value the setting search can draw, and verify certificates of **every ladder rung** before the sweep: 679 proofs first failed on one missing register rule.
* Counterexample-guided refinement of the histories added nothing over a control with plain short histories.

## bdfa5 sweep (2026-12-30): an exact window, and search where the proofs are

* 1,899 proofs (0.69%) on the bdfa4 survivors in 10.6 core-h (179 per core-hour). Keeping the top blocks or runs of the history side exact is new; rerunning the winners with the window keys removed still proves 1,337 of the 1,899, so about 30% depend on the window and the rest come from the wider setting search (mirrored sides, new tag combinations, larger caps).
* Screen on undecided machines that are one transition away from a proved one: there the search saw settings differ (19 to about 340 proofs on 3,109) where random survivors gave single-digit counts. Then order the ladder on random survivors, or the yield estimate is far too high.
* Mirroring mattered this time (664 of 1,899 wins, against 172 of 6,481 in bdfa4): re-test discarded symmetries after the abstraction changes.
* The pilot estimate was 3.7 core-h; the sweep took 10.6, the same binary being about 3 times slower on the same machines after the session resumed. Re-time a sample just before quoting a duration.
* Sweep settings must pass the checker's `parse_rung` inside the search loop: the engine accepts values (`ex=9`) that the checker rejects.

## bdfa6 sweep (2026-12-31): start the invariant late

* 1,440 proofs (0.53%) on the bdfa5 survivors in 7.6 core-h (189 per core-hour). A closure or automata proof need not contain the blank starting configuration: simulate a finite prefix, then close from there. Top settings that proved 0 of 3,254 pilot machines proved 23 with `st=5000`. This applies to any closure method (FAR, CPS, RepWL, rule sets): try it wherever the start is hard-coded.
* In the sweep the late start was needed for 587 of 1,440 (41%); the rest came from larger caps and block sizes found by the same search. Ablate on the final results, not only in pilots, before crediting a feature.
* Re-run old setting families when the problem they are asked to solve changes: settings that had saturated paid again, and block sizes 2-6 mattered again (48% of wins, against 20% in bdfa5).
* The earlier "yield is falling fast" (bdfa4 2.31%, bdfa5 0.69%) was about the feature set, not the method (bdfa6 0.53% at about the same rate per core-hour as bdfa5).

## ind sweep (2027-01-01): rules plus a round map, halting and non-halting

* A second level above loop rules pays off: proving the map from one round to the next and iterating it by divide and conquer on residues reaches 1e8 rounds in seconds. It gave 139 of the 148 halters.
* The yield (0.45%) was set by what the rule finder and the one-exponent anchor can express, not by time: 7x the budget found nothing more on a 2,000-machine pilot.
* Failures on that pilot: no anchor (several large exponents or irregular tape), a round that never closes, and an unbounded set of tape words (counters). Each needs a richer language, not more time.
* Checker strictness costs proofs: a later rule can change the route of a symbolic run, so the checker retries with fewer rules.
