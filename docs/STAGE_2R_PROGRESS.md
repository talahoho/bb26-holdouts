# Stage 2r (2026-11-16): busycoq inductive deciders on the undecided list

Repo `talahoho/bb26-holdouts`, branch `decider-expansion`. Source catalogue: `ccz181078/busycoq`, branch `BB6` (commit 33209bc).

## Result in one paragraph
**No machine decided.** The busycoq decider RWLAcc was ported to Python for any alphabet (`tools/deciders/rwlacc.py`, plug-in `rwlacc`, tier `rwlacc`, claim kind) and run over all 362 undecided machines: 2,534 screen runs (block sizes 1, 2, 3, 4, 5, 6, 8; 3 s each, about 6e5 macro steps median) and 48 deeper runs (24 machines with the most compact configurations, block sizes 2 and 3, 45 s, 3e6 to 1.9e7 macro steps). **0 claims**: 2,466 time-outs, 116 runs where the macro step is undefined (a bounded run exceeds 3200 steps or a parametric run must be popped; 66 machines, block sizes 4 to 8). Table: `list/rwlacc_sweep_2r.tsv`. Undecided says nothing about the machines.

## What busycoq has (catalogue of `verify/` and what was done with it)
| busycoq decider | file | status here |
|---|---|---|
| RWLAcc (macro machine over blocks, run-length sides with affine parameters, loop generalisation) | `RWLAcc.v` | **ported and swept** (this stage) |
| Inductive (nested repeaters, rule finding by specialisation, symbolic proof terms) | `Inductive.v` (8.9k lines), `Inductive_inf.v` is the generic entry point | **not ported** (symbolic prover; see below) |
| RRBA / UBRRBA (record-breaking analysis) | `RRBA.v` (5k lines), UBRRBA in `Inductive.v` | not ported |
| LongAcc, LongLoop (generalised longitudinal analysis) | `LongAcc.v`, `LongLoop.v` | not ported |
| TC (translated cycler) | `TC.v` | skipped on purpose: translated cyclers do not occur in these holdouts |
| CTL deciders (n-gram CPS, RWL_mod, FAR, MitM) | `CTL.v` | already covered by `ngram_cps`, `blockdfa`, `far`, `wfar` |

busycoq has **no 2-state 6-symbol instance**: `BB62.v` is 6 states and 2 symbols, `BB25.v` is 2 states 5 symbols. Its executable `Inductive_inf.v` (`./decider`, arbitrary states and symbols) would run Inductive and UBRRBA directly on our strings, but it needs Coq 8.20 and a native OCaml build. **That build failed here**: conda-forge offers Coq 8.12 only (too old), and a Coq 8.20 source build failed on inconsistent conda OCaml packages (zarith only for OCaml 4.11, findlib for 5.x, dune 3.25 too new for Coq 8.20's build files); apt and opam are blocked. Next session: try a machine with Coq 8.20 and `make && make decider` in `verify/`, then `./decider --block-size N "<string>"` and `./decider UBRRBA N "<string>"`.

## The port
`rwlacc.py` follows `RWLAcc.v` function by function (`pop`, `push`, `push'`, `RWL_step`, `match_config`, `check_loop`, `RWL_step'`). Parameters as in busycoq's pipelines: block size `bsz`, bounded run `bmaxT` = 3200, minimum count `mnc` = 0, `T` macro steps. The original is Coq-verified, **the port is not**, so the plug-in is a claim decider and could never give Proved by itself. Two independent checks against the real machine, both in `tests/rwlacc_test.py` (10 checks, part of `tests/run.py`):
* every macro step of the real trace (first 300 on 500000 and 500100, first 2000 on two busycoq machines) is reproduced by a plain simulator;
* a claimed loop is replayed: instance i of the generalised configuration reaches instance i+1 on the real machine (base counts clamped to 5), for i = 0..3; a corrupted state is rejected.
Positive controls: busycoq's own examples from `RWLAcc_v2.v` (five machines, block sizes 2 and 3) are claimed non-halting as in busycoq (9,788 to 131,105 macro steps); the 36-digit exponent loop on the first one shows the acceleration works. Negative controls: halters 500013 and 500026, `HALT_AT_ONCE`, `HALT_AFTER_TWO`. Contract: `tests/deciders_contract.py` 501 checks, 0 failed.

## Why this is weak evidence about the list
* busycoq proves with T = 10^8 macro steps in native code; the Python port reaches 10^6 in 3 s and about 2·10^7 in 45 s, i.e. 0.6% and 20% of busycoq's budget. busycoq's own examples needed 10^4 to 10^5 macro steps, but its harder ones need block sizes up to 30 and long runs (one control with block size 4, `1RB0LB_0RC---_0RD0LE_0RE0LA_1LF0LA_1LC0LF`, did not close in 30 s).
* The 362 survivors already resisted n-gram CPS, FAR, RepWL, block CPS with history, MitM-WFAR and rule-set induction; busycoq's own BB(2,5) work leaves 37 holdouts after all of its deciders.
* Block sizes above 8 and `mnc` > 0 were not swept; block sizes 4 to 8 hit "macro step undefined" on 116 runs (more on larger blocks), so larger blocks need larger `bmaxT`.

## Not done / next steps
1. Get Coq 8.20 running and use busycoq's `./decider` (Inductive, UBRRBA) directly; Inductive is the decider that handled "Finned", helix, Bell and sync-bouncer counters.
2. C++ core for `rwlacc` (counts need big integers: the first control reaches 3.5·10^37) to reach T = 10^8; sweep block sizes 9 to 30 and `bmaxT` > 3200.
3. Port RRBA / UBRRBA (UBRRBA proves halting: relevant to the halt hunt).
4. Machines closest to a claim: none observed; no loop candidates (a `match_config` success) were counted. Log them next time.
