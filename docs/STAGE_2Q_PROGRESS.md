# Stage 2q (2026-11-14/15): halt hunting with an unbounded hashlife and a Cascade engine; four new halters

Repo `talahoho/bb26-holdouts`, branch `decider-expansion`. Builds on `STAGE_2P_PROGRESS.md`. Companion document: `docs/CASCADE.md` (the forum post, comparison, parameters).

## Result in one paragraph
**Four new halting machines: 500308, 500342, 500362, 500234.** Fifteen list machines now carry the label Halts (11 before). Three are confirmed by plain C (500308, 500362, 500234); 500342 by two independent algorithm families (hashlife and Cascade), plain C not run (about 66 min). 124 Proved, 15 Halts, 362 unknown. All four were missed by stage 2p's engines, which had reached 10^9.8, 10^11.87, 10^11.55 and 10^9.6 steps on them (500308, 500362, 500234, 500342); the new engine found each in 0.4 to 5.6 s.

| id | halts after | tape at the halt | `hl2` time (best configuration) | configurations that halt | confirmation |
|---|---|---|---|---|---|
| 500308 | 137,438,988,332 (= 2^37 + 34,860) | 37 cells for all of 1e5..1.3e11, 46 in the last phase | 0.41 s (66k nodes) | 7 of 15 | plain C 3 min 44 s; Cascade k = 8..21 |
| 500342 | 2,791,790,408,479 | 34 to 37 cells | 0.96 s (174k nodes) | 6 of 15 | Cascade k = 11 (570 s); plain C not run |
| 500362 | 962,389,045,738 | span -1,201,486..24 | 2.1 s (5.2M nodes) | 13 of 15 | plain C (3 checkpointed slices, ~20 min) |
| 500234 | 1,780,607,461,378 | span -24..1,089,525 | 5.6 s (22M nodes) | 5 of 5 tried | plain C (6 slices, ~40 min) |

**Rule found (500308, observation not proof).** The 3/5 digits between the end markers behave as a binary counter (5 = 0, 3 = 1, last cell most significant) that increases by exactly 1 per checkpoint for the first 40 checkpoints and jumps only when a digit is appended; the register is 33 digits from step about 1e5 on; steps are 2^37 + 34,860. Not checked beyond 4e5 steps; no Lean model. Details in `machines/500308/result.json`.

## What was built
* `tools/hl2.cpp`: two-sided **unbounded hashlife**. The tape is one hash-consed tree whose root grows by one level whenever the head leaves it; memoised "run until the head leaves this node" over (node, entry side, state) with u128 steps; head started at an arbitrary offset inside the root (`runAt`); **copying garbage collection** of the node table when 3/4 full; on a timeout the steps already completed in the unwound frames give a **valid lower bound** (`steps`), so timed-out runs have a reach. Parameters: initial level, start offset (1/65536 units).
* `tools/casc.cpp`: **Cascade** from the forum post (head-centred window, memo from (state, window) to (window, exit, steps), no compression, no hierarchy), k symbols, independent left and right radii, byte-array keys (window up to 63 cells), exact stop at N steps for validation.
* `tools/jitck.py`: plain-C machine-specific simulator with a checkpoint file, so a plain-C confirmation of 1e12 steps can be run in 7-minute slices (reproduces 500026 in 3 slices).
* Drivers: `hunt3.py` (screens), `deep3.py` (longer runs of the best configurations), `h2h3.py` (equal-time comparison), `parstudy3.py` (parameter sweep), `feat3.py` (telemetry).
* Tests: `tests/engines3_test.py` (fast, 8 checks, 10 s: Cascade step-exact against plain C on 16 (machine, window) pairs incl. asymmetric, a negative control, `hl2` halting count in 4 configurations, lower bounds below the halt, no false halt, window refusal) and, under `--slow`, `hl2` on the four new halters and Cascade on 500308.

## Validation
* Cascade vs plain C at 3e7 steps: 50 of 50 identical (state, head, tape) before the byte-key rewrite, 16 of 16 after.
* `hl2` halting counts: 500013, 500026, 500033, 500109, 500193, 500324 reproduced exactly; 60 runs on all 15 halters with 1 s limits: 9 halted at exactly the right count, 51 timed out with a bound below the halting step, **0 violations**.
* New halters: see the table. Registry: 153 records, 0 errors.

## Hunt (366 undecided machines; 2 cores)
| screen | what | machines | halters found |
|---|---|---|---|
| S1 | `hl2` 3 levels x 4 offsets at 0.5 s, Cascade k = 4, 6, 8, 10 at 0.5 s | 366 | 500308 |
| S2 | `hl2` level 12 / 40000, level 12 / 60001, level 14 / 40000 at 2 s | 364 | 500362 |
| S3 | `hl2` level 12 / 40000 at 15 s, on the 181 machines whose root level had reached >= 13 after 1 s | 181 | 500234 |
| S4 | `hl2` level 8 / 1000, level 16 / 60001, level 16 / 65000 at 2 s | 362 | none |
| deep | 58 machines (top by new screen, top by stage 2p, Cascade leaders), two `hl2` configurations and Cascade (best k and k = 11) at 20 s | 58 | none |
| random sample | 30 machines, equal time, `acck` vs `hl2` vs Cascade | 30 | 500342 |

Findings that shape the next hunt: the 0.5 s screen **missed** 500342 (needs 0.96 s), 500362 (2.1 s) and 500234 (5.6 s); every found halter halts in a handful of configurations only; levels and offsets that fail on one machine work on another.

## How long each machine simulates (`data/accel3/accel3_reach.tsv`)
Exact lower bounds, new engines (0.5 to 20 s per configuration) against stage 2p (3 to 180 s), 362 non-halting machines: median log10 reach 12.94 against 11.78; >= 1e12: 254 against 151; >= 1e14: 85 against 56. New reach is >= 1 order above stage 2p on 165 machines, within one order on 130, more than one order below on 67 (the stage 2p top machines ran 180 s). **Union of both: median 13.19; >= 1e14 on 136 machines; >= 1e16 on 59; >= 1e18 on 16; three machines >= 1e20.** Per machine: column `base2p_log10` (stage 2p), `new_best_log10`, `new_best_config`, `halt_steps`.

Large gains: 500412 10^9.1 -> 10^16.3, 500499 10^9.7 -> 10^15.4, 500091 10^10.9 -> 10^16.5, 500345 10^10.3 -> 10^15.8, 500042 (exponential counter) 10^10.5 -> 10^17.0 (offset-sensitive: 10^7.7 for the worst offset).

## Fast expanders (new class, not halters)
500469, 500258 and 500170 reach the level cap (tape 2^62 cells) in `hl2` after 4 s, 4 s and 16 s, with lower bounds 10^21.28, 10^21.23 and 10^20.76 (stage 2p: 10^13.0, 10^12.95, 10^9.2). Plain simulation shows tape width about steps^0.88 on 500469 (1,865 / 13,430 / 104,745 cells at 1e5 / 1e6 / 1e7 steps) and about steps^0.89 on 500258. These are self-similar expanders that hashlife follows in log time; the large reach says "very far from a halt", not "close". 500170 shows a regime change (10^8.7 at 8 s, 10^20.8 at 16 s). No claim beyond the observation; candidates for rule extraction (handoff item 1) rather than halt hunting.

## Halting-likelihood signals (answers handoff item 0b, weakly)
Telemetry of `hl2` at 1 s (level 12, offset 40000) on all 366 machines and the 11 known halters not reached in 1 s (`data/accel3/feat.jsonl.gz`): root level separates them best (AUC 0.75: halters median 18, others median 12); node count AUC 0.60, reach 0.55, memo hit rate 0.49, GC count constant 0. Keeping level >= 13 keeps 11 of 11 halters and 181 of 363 others (share of halters 5.7% against a 2.9% base rate). **Eleven positives, and they come from engines that favour growing tapes: this is a hint for ordering runs, not a model.** The two bounded-width halters found (500308, 500342) have root level 12 and would be missed by it.

## Not done
* Plain-C confirmation of 500342 (checkpointed tool ready: `jitck.py`, 8 slices); Lean models or closed forms for any halter; no non-halting proof from any engine.
* Level cap 62 (positions are u64): the three expanders stop there.
* Cascade is not combined with hashlife (proposal in `docs/CASCADE.md` section 5); no adaptive window radius; no read-set keys.
* The remaining screens covered 3 to 15 offsets per machine; 362 machines have no halt within 20 s in any of them. That says nothing about their behaviour.

## Next steps
1. **Portfolio hunt at 5 to 30 s** on every machine: 12 (level, offset) pairs including level 8 / offset 1000 and levels 12 to 16, plus Cascade k = 17 to 23 for machines whose tape stays narrow (width < 100 at 1e9 steps). Cost about 2 hours on 2 cores; stages 2q found 4 halters in about 3 hours of screens.
2. **Raise the root cap above level 62** (u128 positions) and see where 500469, 500258, 500170 go; extract the growth law (width about steps^0.88) and try the handoff item 1 route (longitudinal fit to `ruleset` lemma).
3. **500308 counter law**: verify the +1 increments over the full 2^35 range with Cascade (k = 21 reproduces the run in 0.4 s: instrument it to log checkpoints) and write a Lean model; this is the easiest halter to formalise.
4. **Plain-C confirm 500342** (8 slices of `jitck.py`).
5. **Hashlife with Cascade leaves** (window memo for levels 0 to 3) and an adaptive Cascade radius; measure on the 30-machine sample.
6. **Machines at 10^9 to 10^10 under every engine** (500011, 500016, 500022 and 40 others): the hunt gives no reach there; they are the irregular ones, not the slow ones.
