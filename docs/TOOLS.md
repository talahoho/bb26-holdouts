# Tools

"Swept" means run over the whole undecided 389,503 list.

## Non-halting deciders (`tools/deciders/`)

Each proof decider has a separately coded checker `*_check.py` (n-gram: `certcheck.py`) with the soundness argument in its docstring.

| Decider | Idea | Gives | On this list |
|---|---|---|---|
| `sweeps/farx_sweep/src/farx.cpp` | FAR, one start state, C++ + Kissat; checked by `far_check.py` | proof | **swept** (d6, d7, d8 mirrored) |
| `far.py` | FAR, separate or shared automata, SAT via python-sat | proof | **swept** |
| `ruleset.py` | induction with lemmas for nested-loop bouncers | proof | **swept** |
| `blockdfa.py` | closure over generated block DFAs (mxdys RWL_mod) | proof | pilots 0; one single-machine proof |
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
| `sweeps/halter_sweeps/src/` | batch and resumable forms: `hlb`, `hlb2`, `hlx`, `hlz` (hashlife), `hcasc` (Cascade), `brent.c` (exact cycle check) |
| `tools/jitk.py`, `jitck.py` | machine-specific compiled plain simulator (about 7e8 steps/s), `jitck` checkpointed |
| `tools/fast.c`, `plaink.c`, `prof.c` | plain simulators (references for cross-checks) |
| `tools/profile.py`, `laws.py` | growth class, exact edge-time laws, snapshots for one machine |

## Drivers

| Tool | What it is |
|---|---|
| `tools/decide.py` | decider ladder on one machine; named tiers of parameter rungs |
| `tools/verify_cert.py` | re-check a certificate without searching |
| `tools/build_status.py` | rebuild status table and undecided list |
| `sweeps/*/sweep.py` | resumable whole-list drivers; `sweeps/run_queue.sh` resumes the 12-08 sweeps |
