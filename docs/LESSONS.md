# Lessons

## What decides machines on this list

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

## Halting sweeps

* A cheap macro engine run over the whole list found 1,922 halters (0.5% of the undecided list) in 6.6 core-hours after hashlife hunts had found 313: the earlier engines left a large pool of halters of 1e8-1e13 steps behind. Measure each engine on the known halters before choosing one (bmm re-finds 73 of 322, hashlife with a fixed call budget about half, and they overlap only partly).
* Use work budgets (macro steps, hashlife calls), not seconds, so a sweep is reproducible.
* A pilot hit on the earlier-work targets is not a result; only the single full-list run is counted.

## Operations

* The cloud sandbox only keeps jobs alive while a session is active and restarts every 4-10 hours: small atomic chunks, a driver that skips finished ones, a frozen shuffled input list.
* One commit per finished sweep; no per-chunk checkpoint commits.
* The git proxy refuses tag pushes and branch deletion.
