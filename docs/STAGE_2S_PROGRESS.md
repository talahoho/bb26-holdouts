# Stage 2s (2026-11-17): targeted re-runs of the implemented inductive deciders

Repo `talahoho/bb26-holdouts`, branch `decider-expansion`. No code changed; two parameter re-runs chosen because the stage 2n / 2r failures were limits, not refutations.

## Result: no machine decided (124 Proved, 15 Halts, 362 unknown, unchanged)

| Decider | Selection | Parameters | Outcome | Table |
|---|---|---|---|---|
| `rwlacc` (busycoq RWLAcc port, claim kind) | the 66 machines whose 2r run was INCONCLUSIVE ("macro step undefined": bounded run over `bmaxT` 3200) | `bmaxT` 100000, block sizes 4,5,6,8,10,12, 30 s, 2 jobs; budget 3000 s, so **208 of 396 runs done** (block sizes 4, 5, 6 and part of 8) | 0 claims; 200 time-outs, 8 still undefined (500024, 500029, 500192, 500292, 500404 at bsz 6; 500024, 500029, 500062 at bsz 8) | `list/rwlacc_sweep_2s.tsv` |
| `ruleset` (rule-set induction, proof kind) | all 362 undecided; only the 75 that hit the 20 s limit in 2n can change | 120 s per machine instead of 20 s, `max_steps` 4000, budget 300000 | 0 proved. 270 `no_family`, 63 `time_limit`, 29 `derivation_failed` | `list/ruleset_sweep_2s.tsv` |

## What the re-runs show
* **RWLAcc**: raising `bmaxT` turns almost all "undefined" runs into plain time-outs, so the 2r failures were the cap. Still 0 loop candidates. The Python port reaches about 2e7 macro steps in 45 s; busycoq uses 1e8 natively. Block sizes 10 and 12 and the second half of block size 8 were not reached.
* **Rule-set**: 12 of the 75 time-limit machines now finish the symbolic derivation and fail (`time_limit` to `derivation_failed`): ids 500118,500130,500140,500165,500191,500197,500223,500217,500271,500330,500334,500351. That is a genuine negative within `max_steps` 4000, not a cut-off. 63 still need more than 120 s or recursive lemmas (Hanoi-style sweeps). The 270 `no_family` machines have no bouncer-shaped left-edge family, so no time limit helps them.
* Undecided says nothing about the machines.

## Not run on purpose
Cyclers / translated cyclers (absent from the list); the 2,466 plain RWLAcc time-outs at block sizes 1 to 8 (more seconds in Python gives roughly nothing: 20% of busycoq's budget already failed); `rwlacc` on halters.

## Next
1. busycoq's own `./decider` (Inductive, UBRRBA) needs Coq 8.20: unchanged blocker from 2r.
2. C++ big-integer core for `rwlacc` (T = 1e8, block sizes 9 to 30, `bmaxT` over 100000) is the main route for the rest.
3. Finish the remaining 188 runs of `rwlacc_sweep_2s.tsv` (`--bsz 8,10,12`, same arguments: resumable).
4. For the 63 `time_limit` machines: recursive-lemma search (exponential sweeps), not more seconds.
