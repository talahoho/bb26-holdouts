# Cascade, hashlife and this project's accelerators (stage 2q)

Source: a forum post by a bbchallenge community member (text supplied by the project owner, 2026-11-14). The post describes the method, results and a comparison with hashlife; it contains **no code**. `tools/casc.cpp` implements the method as described, generalised to k symbols and asymmetric windows. It is validated step-exact against the plain simulator (`tests/engines3_test.py`), but it is not the author's program, and speeds quoted from the post were not reproduced (other CPU, other machines).

## 1. What the post says

**Method.** (1) Take the tape window `[head - k, head + k]`. (2) Simulate it directly until the head leaves the range. (3) Store initial and resulting tape in a hash map. (4) Take the next window (centred on the head again). (5) If seen before, jump to the stored result.

**Reported results.** Variants with k = 6 and k = 7. A longer window skips more steps; the limits are memory (an i7-1065G7 has 8 MB L3; 15-symbol tapes may not fit; a smaller variant wraps the window in a `u128`, which is why larger k was not used) and raw simulation speed (on bouncer-like behaviour Cascade is almost useless). Best on counters and shift-overflow counters; up to 1e9 steps/s after a day of tuning; run on unaccelerable 2x5 machines (`1RB3RB1LA2LA3RA_1LB2RA4RB0LA---` does not halt in 2e13 steps). New: custom start tapes taken from macro simulators (used for a 6-state machine reached at step 12324002306780801, with a claim that it is a translated-cycler-like TC after all; not checked here, it is a different machine family).

**Self-description.** Either (1) an accelerated direct simulator (even slow behaviour several times faster than direct), or (2) something between direct simulation and macro machines, faster than macro simulators on machines where no rules are proved or rules give little acceleration. Chain steps (shift rules) are faster on some machines; the author is working towards them.

**Differences from hashlife as the author states them.** Windows have fixed size and are not powers of two; the tape representation differs (no compression at all in Cascade); nothing is dynamic: windows never build a bigger window (the author's first idea was to grow windows, now considering something different).

## 2. How the pieces differ

| | direct | block macro (`acck b`) | hashlife fixed level (`acck -L`) | hashlife unbounded (`hl2`) | Cascade (`casc`) |
|---|---|---|---|---|---|
| memo unit | none | block of b cells on a fixed grid | node of 2^L cells on a fixed grid | tree node of any level, hash-consed | window of 2k+1 cells **centred on the head** |
| key | - | (state, entry side, block) | (state, entry side, node) | same | (state, whole window) |
| alignment | - | phase parameter (moves reach by up to 3.5 orders) | phase parameter | start offset parameter (2 to 9 orders, section 4) | none: windows are head-relative |
| hierarchy | - | none | binary, inside one level | binary, all levels, grows on demand | none |
| tape representation | array | run-length stack of blocks | run-length stack of nodes | one tree | plain array |
| repeated structure | - | run-length chain steps over equal blocks | same | free (equal subtrees are one node) | not used |
| result of one memo hit | 1 step | up to b cells crossed | up to 2^L cells crossed | up to 2^level cells crossed | up to k+1 cells crossed, any number of steps inside |
| growth of the skip | none | fixed by b | fixed by L | **adapts** (calls grow with log of the run on self-similar tapes) | fixed by k; doubles roughly per +1 of k (measured) |

The project's `acck` already combines direct, block macro, hashlife nodes, chain steps and a polynomial longitudinal fit; the owner's earlier description of "cascade" (skipping part of the tape using known, not fixed, repeating structures) was built as that combination (`STAGE_2P_PROGRESS.md`). The post shows that the **name** denotes a narrower thing: a head-relative window memo with no compression and no hierarchy. `casc` is that narrower thing, so it can be compared to the rest cleanly.

## 3. Measurements (all runs exact, numbers from `data/accel3/`)

**Window radius is the main parameter, and its payoff is exponential.** 500308 (halts at 137,438,988,332 steps; tape 37 cells wide), Cascade only, two runs at a time on 2 cores:

| k | window cells | windows applied | steps per window | table entries | wall time |
|---|---|---|---|---|---|
| 6 | 13 | 2,179,305,800 | 63 | 1,126 | 113 s |
| 8 | 17 | 673,586,482 | 204 | 5,316 | 51 s |
| 10 | 21 | 201,515,255 | 682 | 22,635 | 25 s |
| 11 | 23 | 109,103,237 | 1,260 | 55,386 | 10 to 16 s |
| 13 | 27 | 31,461,070 | 4,369 | 230,346 | 5.8 s |
| 15 | 31 | 8,913,208 | 15,420 | 1,048,721 | 3.1 s |
| 17 | 35 | 2,490,457 | 55,186 | 1,179,746 | 2.0 s |
| 19 | 39 | 688,199 | 199,708 | 327,763 | 0.9 s |
| 21 | 43 | 188,469 | 729,239 | 90,180 | 0.4 s |

Steps per window grow by about x1.85 per extra cell of radius; the table grows by about x2.1 per cell until the window is as wide as the register (37 cells), then shrinks, because the window then holds the whole configuration. Unbounded hashlife (`hl2`) halts the same machine in 0.41 s with 66,325 nodes and 1.8e6 calls. With the 64-bit key of my first version (k <= 11) Cascade was 40 to 270 times slower (113 s at k = 6, 10 to 16 s at k = 11, against 0.41 s) than hashlife on this machine; with byte-array keys (k up to 31) it matches it. **The post's own remark about wrapping the window in a wider integer is exactly the binding constraint**; so is memory in the dense case, but not here (a few MB).

**Asymmetry does not matter.** (kL,kR) = (2,10), (10,2), (4,8), (8,4) differ by at most 0.3 orders from each other and sit between the symmetric k = 5 and k = 9 values (12 machines, 2 s each, `data/accel3/par.jsonl.gz`). The window size, not its shape, is what counts.

**Hashlife is highly sensitive to its start offset and root level; Cascade is not.** Over 15 (initial level in {8, 12, 16}) x (start offset in {1000, 21845, 40000, 60001, 65000}) configurations, 2 s each, the best and worst reach on the same machine differ by 2.1 to 9.3 orders (500042: 10^7.7 to 10^17.0; 500091: 10^7.4 to 10^16.3; 500193: 2.1 orders, and 7 of 15 configurations halt). Cascade windows are re-centred on the head, so there is no alignment parameter; its reach moves smoothly with k.

**Random sample, equal time.** 30 machines drawn at random (seed 7), 3 s per configuration, median log10 of exact reach: `acck` (6 configurations) 11.81; `hl2` (4 configurations) 12.14; Cascade k = 6 and 10 (64-bit keys) 8.86; Cascade k = 11, 17, 23 (byte keys) 9.35; best of new engines 12.14; union with `acck` 12.81. Cascade with k <= 23 beats `acck` by >= 1 order on 7 of 30 machines and loses by >= 1 on 14; it beats `hl2` by >= 1 on 2 and loses by >= 1 on 19. Selection effects are absent here but n = 30 is small. Where Cascade does win, the tape is narrow: 500308 and 500342 (width 37), and 500110 (10^14.2 against 10^13.0 hashlife, 10^11.3 `acck`).

**Wide tapes.** On 500362 (tape 1.2 million cells at the halt) and 500234 (1.1 million cells) Cascade reached 6.9e9 and 4.0e9 steps in 20 to 30 s with k = 10, while hashlife halted them in 2.1 s and 5.6 s. A window applied moves the head at most k+1 cells, so crossing a wide tape costs (width / k) windows per sweep; hashlife crosses a periodic or self-similar region in log time.

**Independent confirmation role.** Cascade is a different algorithm from hashlife and from the run-length macro engine. It reproduced the halting counts of 500308 (k = 8, 10, 11 and up to 21) and 500342 (k = 11), and so serves as the second algorithm family where plain C would take too long (500342: about 66 minutes).

## 4. Parameters and accelerator classes

Parameters that exist in the engines and what was measured:

1. **Window radii (kL, kR)** (Cascade). Exponential payoff, asymmetry irrelevant, limited by key width and memory. Not tried: radius that adapts to the hit rate (grow k while the table has room; the author's own plan).
2. **Alignment** (block macro `phase`, hashlife level and start offset). Large effects (3.5 to 9 orders) and no rule yet to choose them; the effective policy is a portfolio of short runs (section 5).
3. **Level / block size** (b, L). Direct blocks win on machines with short chain steps; hashlife nodes on self-similar ones (`STAGE_2P_PROGRESS.md`).
4. **Tape representation.** Raw (Cascade), run-length stack (`acck`), hash-consed tree (`hl2`). Hash-consing gives repeated structure for free; run-length gives unbounded repeat counts (chain steps) that a tree gets only for power-of-two-aligned runs. A hybrid (tree whose leaves are Cascade windows) is untested.
5. **Memo key.** Whole window (Cascade) versus read set (only the cells the simulation touched). A read-set key would make entries match more often but needs a second lookup; untested.
6. **Memo policy.** Unbounded table with a 70% fill stop (Cascade); copying garbage collection (`hl2`, never triggered on the halters, triggered up to 22 times on the thrashing configuration of 500193).
7. **Exit rule.** Cascade leaves when the head is outside the window; one could leave only after the head has moved d cells inside (hysteresis). Untested.

Classes of behaviour the evidence separates:

* **Bounded-width register machines** (500308: 33-bit counter, width 37; 500342: width 37): Cascade with a large window ~ hashlife in time; both reach 10^11 to 10^12 in about a second. Direct simulation takes minutes (3 min 44 s for 500308).
* **Spreading tapes** (500362, 500234, most holdouts): hashlife with a suitable start offset; Cascade and direct are far behind.
* **Fast self-similar expanders** (500469, 500258, 500170: tape reaches 2^62 cells, see `STAGE_2Q_PROGRESS.md`): hashlife only.
* **Bouncers and polynomial-regular machines** (62 machines with a verified polynomial series): run-length chain steps and the longitudinal fit of `acck`; the post agrees that Cascade is almost useless on bouncers.

## 5. Implications for the project's hashlife simulators

1. **Never run one configuration.** Reach and even the verdict "halts" depend on (level, offset) by orders of magnitude: 500193 halts in 0.8 s at level 12 / offset 40000 and thrashes for 100 s at level 16 / offset 21845. The hunt should run a portfolio of short runs (about 12 configurations at 0.5 s found one halter; 3 configurations at 2 s found one more; one at 15 s found a third; none of the screens alone found all four).
2. **Keep the start off a node boundary.** A head that starts on the root midpoint and wiggles around its start pays one top-level call per wiggle (151 million calls at level 5 on 500193). The `runAt` descent of `hl2` places the head at an arbitrary offset.
3. **Make the root grow on demand, drop the node cap.** `hl2` has no block size and no node cap to choose; the copying GC kept every run inside a 2^25-node table.
4. **Do not stop at short budgets on machines that look slow.** Reach versus time is heavy tailed: 500170 sat at 10^8.7 from 1 s to 8 s and reached 10^20.8 (level cap) at 16 s. Linear extrapolation of reach (the stage 2p priority) misses such jumps.
5. **Use Cascade as the cheap second family** for confirming halts on narrow tapes, and as a candidate leaf for hashlife (its window memo skips the level-0 to level-3 recursion that dominates `hl2` time). The latter is a proposal, not a result.
6. **Report reach as a lower bound that survives timeouts.** `hl2` sums the steps of the sub-runs completed in every frame it unwinds on a timeout; checked on all 15 halters in 60 runs, no bound exceeded the halting step.
7. **Hashlife reach is not distance to a halt.** The three highest reaches (10^20.8 to 10^21.3) belong to machines whose tape grows without bound at about steps^0.88; they are the best non-halting evidence in the list, not the closest halters.
