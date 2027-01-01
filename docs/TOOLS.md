# Tools

"Swept" means run over the whole undecided 389,503 list.

## Non-halting deciders (`tools/deciders/`)

Each proof decider has a separately coded checker `*_check.py` (n-gram: `certcheck.py`) with the soundness argument in its docstring.

| Decider | Idea | Gives | On this list |
|---|---|---|---|
| `sweeps/farx_sweep/src/farx.cpp` | FAR, one start state, C++ + Kissat; checked by `far_check.py` | proof | **swept** (d6, d7, d8 mirrored) |
| `far.py` | FAR, separate or shared automata, SAT via python-sat | proof | **swept** |
| `ruleset.py` | induction with lemmas for nested-loop bouncers | proof | **swept** |
| `blockdfa.py` | closure over generated block DFAs (mxdys RWL_mod) | proof | pilots 0 with untagged histories (tagged version swept: `bdfa`) |
| `bcps_h.py`, `block_cps.py`, `ngram_cps.py` | closed position sets, with or without history | proof | pilots 0 (C++ ports: `sweeps/nonhalting_far/bcps.cpp`, `tools/ngc_ngram_cps.cpp`) |
| `repwl.py`, `repwl3.py`, `repwlmod.py` | repeated word lists | proof | pilots 0 |
| `ctl.py` | closed tape language | proof | pilots 0 |
| `wfar.py` + `wfar_search.c` | weighted automata (counting) | proof | pilot n = 8: 0 |
| `backward.py` | backward reasoning from halting cells | proof | pilots 0 |
| `bouncer.py` | simple bouncer induction | proof | superseded by `ruleset.py` |
| `rwlacc.py` | port of busycoq RWLAcc | claim | not swept |
| `external.py` | Ligocki's CPS, CTL1-4, Macro_Simulator (fetched on demand) | claim | not swept |
| `accelk.py` | wrapper of `acck` | claim | not swept |

`ngc_ngram_cps.cpp`'s certificates have never been run through `certcheck.py` (it proved nothing).

Public deciders written for 2 symbols or BB(5) (the bbchallenge Python reproductions of RepWL, NGramCPS, FAR; the bouncer and backward deciders) cannot be used here.

## Halt hunting and simulation

| Tool | What it is |
|---|---|
| `tools/hl2.cpp` | unbounded two-sided hashlife |
| `tools/hl3.cpp`, `hl3_sweep.py`, `hl3_validate_exits.py`, `ext_plain.c` | hashlife with free leaf size and branching |
| `tools/casc.cpp` | Cascade: head-centred window memo |
| `tools/acck.cpp` | block macro machine, chain steps, hashlife nodes, polynomial extrapolation |
| `sweeps/bmm_sweep/src/bmm.cpp` | batch block-macro engine with run-length chain steps (`bmm run` / `bmm batch`), halting only, exact step counts; 0.065 s per machine at 24-cell blocks and 17M macro steps |
| `sweeps/bmmc_sweep/src/bmmc.cpp` | `bmm` plus a symbolic excursion memo (top-3 runs of each stack, counts as affine forms, applied only within the remaining budget so results equal plain bmm) and a prune rule; 0.06 s for 299234 (6 s plain); `BMC_W=0` = plain; 180 decisions/core-h on the whole list |
| `tools/bmx.cpp` | from-scratch block-macro simulator (chain steps only): `bmx CODE b phase maxmacro [stopat T [dump]]` gives the exact halt count and halting cell, or the exact configuration at step T; second implementation used to confirm the largest halters and to reach translated-cycle certificates (`cycler_check.py --reach-bmx`) |
| `sweeps/hlw_sweep/src/hlw.cpp` | batch two-sided hashlife (hl2 family, 2-way 16-byte memo) with certified run-away / in-place / translated-cycle detection; one setting over the whole list; confirmation drivers `confirm.py`, `confirm2.py`, `confirm3.py` in the same folder |
| `sweeps/halter_sweeps/src/` | batch and resumable forms: `hlb`, `hlb2`, `hlx`, `hlz` (hashlife), `hcasc` (Cascade), `brent.c` (exact cycle check) |
| `tools/jitk.py`, `jitck.py` | machine-specific compiled plain simulator (about 7e8 steps/s), `jitck` checkpointed |
| `tools/fast2.c` | plain simulator, same results as `fast.c`, about 1.6x faster (3.3e8 steps/s): used to confirm long halters by plain simulation (`sweeps/hlw_sweep/confirm3.py plain:T`); tested by `tests/fast2_test.py` |
| `tools/cascr.cpp` | Cascade window memo with adaptive radius (tournament k=6..24) and an exact chain rule for fixed-point windows (periodic sweeps); `cascr CODE secs [kmin kmax hashbits fixed_k rule slice]`; confirmed all 70 long hlw halters (up to 3.7e16 steps) independently of hashlife; best use: fixed radius (8 for narrow counters, 12-20 otherwise) and `hashbits` 20, not the tournament; `stopat` mode gives the exact configuration after T steps; tested by `tests/cascr_test.py` |
| `tools/fast.c`, `plaink.c`, `prof.c` | plain simulators (references for cross-checks); `tools/cyc.c` is the plain simulator with run-away / cycle / translated-cycle detection (next section) |
| `tools/profile.py`, `laws.py` | growth class, exact edge-time laws, snapshots for one machine |

## Run-away, in-place cycle and translated-cycle detection (certified; added 2026-12-12)

Blank tape start. Every engine below detects the same three kinds of non-halting behaviour, with a certificate that `tools/cycler_check.py` (independent replay, own stepping kernel) re-checks. Run-away = the head is on a fresh blank cell, everything beyond is blank, and reading blanks keeps it moving the same way for ever (a state cycle over blank tape). In-place cycle = exact repeat of state, head and tape. Translated cycle = Lin recurrence: at two frontier times the head is in the same state, has moved `offset` cells, and the cells it used in between are equal at both times; from then on the behaviour repeats shifted for ever.

| Tool | Detection | Output |
|---|---|---|
| `tools/cyc.c` (plain, about 20% slower than `fast.c`) | all three, exact; Brent on the exact configuration, Lin recurrence at frontier records (Brent-spaced checkpoints, both directions); second pass gives the exact preperiod `mu` and the minimal period | `cyc run CODE maxsteps` / `cyc batch maxsteps` (stdin `id code`): `RES kind=HALT\|RUNAWAY\|INPLACE\|TRANSLATED\|BUDGET steps= mu= mu_exact= period= offset= dir= state= head= span= nonblank= window= t1= cert={...}` |
| `tools/hl2.cpp` (hashlife) | in-place: exact repeat of (left node, right node, half, state) inside a node call; run-away and translated: `linwin.h` window test at every root exit (window 1024 cells, 200,000 steps; args 8, 9) | status 5 / 6 / 7, `NH kind=...` and `CERT {...}` lines |
| `sweeps/bmm_sweep/src/bmm.cpp` | run-away: cell-level blank chain at every blank frontier (replaces the old same-state-block test); in-place: exact repeat of state, direction and both run stacks (incremental stack hashes, exact compare); translated: `linwin.h` window test at the 1st, 2nd, 4th, ... blank frontier per direction (env `BMM_LINW`, `BMM_LINSTEPS`) | status 5 / 6 / 7, certificate in column 7 (`-` if none) |
| `tools/linwin.h` | Lin recurrence / run-away on a finite window of tape at a blank frontier, shared by hl2 and bmm | |
| `tools/cycler_check.py` | checker: `cycler_check.py CODE 'JSON'`, `--line`, or `--results FILE` (`id<TAB>... cert={...}` lines). Window certificates from hl2/bmm: closure is checked from the window alone, reachability by replay when the step count is within `--max-steps` (default 4e9), otherwise the result is CONDITIONAL (engine step count not replayed) | exit 0 only if everything is accepted |

Definitions of the reported fields are in the header of `tools/cyc.c`. `mu` for in-place cycles is the least `t` with config(t) = config(t + period); for translated cycles the least `t` at which the Lin condition holds between `t` and `t + period` with the head on the extreme visited cell. A detector fires at the first frontier step at which it recognises the behaviour (the checker may also accept a step before or after that). Tests: `tests/cyclers_test.py` (positive controls on random machines and the four run-aways of the bmm sweep, halter negative controls, corrupted certificates). What this implies for the list (reach, onset, the four late run-aways, which accelerators detect what): `docs/LESSONS.md`, section "Cyclers, translated cyclers and run-aways". Limits: bmm and hl2 find a translated cycle only if its body fits the window (512 / 1024 cells) and its period fits the window step budget; the plain `cyc` has no such limit but runs at plain speed.

`tools/cycler_check.py` options: `--max-steps N` (replay limit, default 4e9), `--reach-cascr SECS` and `--reach-bmx MACRO` (window certificates and run-aways above the replay limit: the step-t configuration is taken from `cascr` / `bmx` in exact-stop mode instead of replay; status CONDITIONAL only if neither reaches t).

## Drivers

| Tool | What it is |
|---|---|
| `tools/decide.py` | decider ladder on one machine; named tiers of parameter rungs |
| `tools/verify_cert.py` | re-check a certificate without searching |
| `tools/build_status.py` | rebuild status table and undecided list |
| `tools/multi_undefined_halters.py` | check / extend `data/halters_multi_undefined.tsv` (halting cell of multi-`---` halters) |
| `sweeps/*/sweep.py` | resumable whole-list drivers; `sweeps/run_queue.sh` resumes the 12-08 sweeps |

## bdfa (tagged block-DFA closure)

`sweeps/bdfa_sweep/bdfa.cpp`: C++ engine, `./bdfa ladder.txt [--all] [--cert] < "id machine" lines`. Wrapper `tools/deciders/bdfa.py` (plug-in `bdfa`), independent checker `tools/deciders/blockdfa_tag_check.py`.

## bdfa4 (one-sided pushdown closure)

`sweeps/bdfa4_sweep/bdfa4.cpp`: C++ engine, `./bdfa4 ladder.txt [--all] [--cert] < "id machine" lines`. Wrapper `tools/deciders/bdfa4.py` (plug-in `bdfa4`), independent checker `tools/deciders/blockdfa_pds_check.py` (certificate kind `blockdfa_pds`), test `tests/bdfa4_test.py`.

## bdfa5 (bdfa4 with an exact window)

`sweeps/bdfa5_sweep/bdfa5.cpp`: the bdfa4 engine plus search-only keys `wn` (window of blocks or runs kept exactly next to the head), `wr`, `wc`, `wi`, `lf`; same usage. Wrapper `tools/deciders/bdfa5.py` (plug-in `bdfa5`), checker `blockdfa_pds_check.py` (same certificate kind; it ignores those keys), test `tests/bdfa5_test.py`.

## bdfa6 (closure with a late start)

`sweeps/bdfa6_sweep/bdfa6.cpp`: the bdfa5 engine plus `st` (start the invariant after that many block steps), `ph` (head cell in the first block), `rs` (start undecorated) and search-only `fo`, `fk` (state folding); same usage. Wrapper `tools/deciders/bdfa6.py` (plug-in `bdfa6`), checker `blockdfa_pds_check.py` version 2 (replays the prefix itself), test `tests/bdfa6_test.py`.

## bdfa3 (block-DFA closure whose tags store a head register)

`sweeps/bdfa3_sweep/bdfa3.cpp`: C++ engine, `./bdfa3 ladder.txt [--all] [--cert] < "id machine" lines`. Wrapper `tools/deciders/bdfa3.py`, independent checker `tools/deciders/blockdfa_mem_check.py` (certificate kind `blockdfa_mem`), test `tests/bdfa3_test.py`.

## bdfa2 (block-DFA closure with crossing counters, side parities, head register)

`sweeps/bdfa2_sweep/bdfa2.cpp`: C++ engine, `./bdfa2 ladder.txt [--all] [--cert] < "id machine" lines`. Wrapper `tools/deciders/bdfa2.py` (plug-in `bdfa2`), independent checker `tools/deciders/blockdfa_reg_check.py` (certificate kind `blockdfa_reg`; it recomputes the tag and register rules from the rung string). Setting keys: `sweeps/bdfa2_sweep/README.md`.

## ind (inductive rule and round-map accelerator)

`tools/ind/ind.cpp` (needs GMP): `ind MACHINE -b 2 -e 200000000 -d 60 -c out.cert`; search wrapper `tools/deciders/ind.py`,
checker `tools/deciders/ind_check.py CERT...` (gmpy2 if present). Certifies halting and non-halting. See `sweeps/ind_sweep/README.md`.
