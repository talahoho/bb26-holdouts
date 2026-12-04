# Stage 2 deciders

| File | What | Status of results |
|---|---|---|
| `ngram_cps.py` | n-gram closed position set, any alphabet, optional per-cell history (fixed h or LRU). Writes a certificate | **Proved** if `certcheck.check` accepts |
| `certcheck.py` | independent checker for n-gram certificates; shares no code with the search | turns a result into Proved |
| `block_cps.py` + `block_cps_check.py` | n-gram CPS over the block macro machine (block size b), semi-naive worklist search | **Proved** if the checker accepts |
| `repwl.py` + `repwl_check.py` | Repeated Word List over the block macro machine (cells or blocks, words `w+`, normal form with parameters Lmax, m) | **Proved** if the checker accepts |
| `far.py` + `far_check.py` | FAR (one automaton for the whole tape) and generalised FAR (separate left/right automata), NFA or DFA, searched with SAT (`pip install python-sat`); certificate = Boolean matrices, checker = finite matrix inequalities | **Proved** if the checker accepts |
| `bouncer.py` + `bouncer_check.py` | bouncer induction (family S(n) of tapes, proved S(n) => S(n+1)); **ability notice: proves 0 of the 501 list machines**, decides only simple bouncers (see `docs/DECIDERS.md`) | **Proved** if the checker accepts |
| `ruleset.py` + `ruleset_check.py` | rule-set induction (stage 2k): affine forms over several parameters, whole-tape lemmas proved by symbolic simulation with explicit lemma hints, induction on one parameter, loop discovery by shape matching (nested loops become lemmas first); independent checker with the soundness argument in its docstring | **Proved** if the checker accepts (proves 38 list machines, all new) |
| `wfar.py` + `wfar_search.c` + `wfar_check.py` | MITM-WFAR (Iijil1's method, re-implemented for k symbols): two deterministic weighted automata with integer weights, accept set of (state, symbol, left WA state, right WA state, interval of weight sums); non-regular languages. C search core (compiled on first use with gcc, Python reference included), independent checker | **Proved** if the checker accepts |
| `repwl3.py` + `repwl3_check.py` | RepWL in the literature form (mxdys / savask / bbchallenge): items B^k / B^k+ over one block of b cells, exponent threshold T, macro machine over blocks, branching on plus items; any alphabet; independent checker | **Proved** if the checker accepts (proves 500010) |
| `repwlmod.py` + `repwlmod_check.py` | RepWL with modular exponents (my own variant): `repwl3` with counts above T kept as residues mod m; equals `repwl3` at m = 1; independent checker | **Proved** if the checker accepts (proves none of the list) |
| `blockdfa.py` + `blockdfa_check.py` | block-DFA closure with generated automata (mxdys' RWL_mod from busycoq `CTL.v`): blocks of b cells, left/right DFA states = bounded run-length histories (count cap, count mod m, newest len1 and oldest len2 runs), set of (macro state, head block, left state, right state) closed under the macro step with inverse transitions over tabulated edges; independent checker takes any pair of partial transition tables | **Proved** if the checker accepts (proves 41 list machines, 34 of them new) |
| `backward.py` + `backward_check.py` | backward reasoning from the halting cells (D4): patterns of known cells around the head with a radius cut, closed under predecessors, start configuration must not be matched; independent checker with a different representation (offset maps) | **Proved** if the checker accepts (proves none of the list; 9.5% of random 2x6 machines) |
| `ctl.py` + `ctl_check.py` | CTL (closed tape language, Ligocki's CTL1 idea): block sets per side and for the head block, started from the real configuration after K block exits; checker re-simulates the real machine | **Proved** if the checker accepts (proves none of the list) |
| `bcps_h.py` + `bcps_h_check.py` | block n-gram CPS with per-block history (fixed or LRU), Ligocki's CPS configuration; reduces to `block_cps` / `ngram_cps` | **Proved** if the checker accepts (proves 16 list machines, 13 new) |
| `rwlacc.py` | busycoq's RWLAcc (`RWLAcc.v`) ported to any alphabet: macro machine over blocks, run-length sides with affine parameters, loop generalisation and acceleration; replay of the induction step on the real machine | **Claimed** only (the Coq original is verified, the port is not); stage 2r swept the 362 undecided machines: 0 claims |
| `macro.py` / `macro_ref.py` | block macro machine: search-side implementation / checker-side reference implementation (no search imports the latter) | |
| `checkers.py` | dispatches a certificate to its checker by `kind`; used by decide.py, registry.py, verify_cert.py | |
| `external.py` | pinned wrappers for Ligocki's `CPS.py` and `CTL1..4.py` (fetched on demand into `.cache/ext/`, MIT) | **Claimed** only |
| `plugins.py` | decider registry and the contract every decider must satisfy (self-tests) | |
| `../registry.py` | machine records: validation, `RESULTS.md`, merge of stage 2 output into `result.json` | |
| `../decide.py` | the ladder (`quick`, `standard`, `deep`), caching, `--list` batch mode, soundness guards | |
| `../verify_cert.py` | re-check a stored certificate, no search | |
| `../legacy/ngramcps_v0.py` | the project's earlier history-free tool, kept for regression (hash-identical to the project copy) | |

## Soundness argument (what `Proved` rests on)

Cells carry an augmented symbol (value, history). The history of a cell is updated when the head leaves it (last h executed (state, read) pairs, or the h most recent distinct ones for LRU); it never influences what the machine does, so the augmented machine simulates the original step for step. The certificate gives sets SL, SR of n-grams. An abstract context is (state, head symbol, the n-1 cells to the left, the n-1 cells to the right, read outward). If the start context is covered, every context reachable by the transition rules stays inside SL / SR (a step creates at most one new n-gram, and the checker requires it to be listed), and no reachable context reads a halting transition, then no real run reaches a halting transition. The blank background is covered by requiring the n-gram of n blanks in SL and SR.

## Adding a decider (contract)

1. Write the search. If it can prove non-halting, write an **independent** checker for its certificate (separate module, small, argument in the docstring). If it only reports success without a checkable object, it is a claim (`kind = 'claim'`) and can never give Proved.
2. Add a `Decider` subclass in `plugins.py`: `name`, `version` (bump it when behaviour changes: it is part of the cache key), `kind`, `run(string, **params)`, for proof deciders `check(string, cert)` and `corruptions(string, cert)`, and `selftests()`.
3. `selftests()` must contain at least one **positive** control (a machine it must prove or claim) and one **negative** control (a halting machine it must not). Cheap fixed machines `RIGHT_MOVER`, `HALT_AT_ONCE`, `HALT_AFTER_TWO` are in `plugins.py`; add a real list machine when you have one. Keep each case under a few seconds.
4. Register the instance in `REGISTRY` and put rungs that use it into `TIERS` in `decide.py`.
5. Run `python3 tests/deciders_contract.py`. It fails if there is no positive or negative control, if a proof decider's checker accepts a corrupted certificate or a certificate for another machine, if a claim decider ever returns `PROVED_NONHALT`, or if a tier names an unregistered decider. A decider that needs the network and cannot run reports SKIP. `tests/registry_tests.py` shows the contract catching an unsound decider, a decider without negative controls and a checker that accepts everything.
6. Run it on the list: `python3 tools/decide.py --list --tier quick --record --out list/slice_decide_quick.tsv`. Newly decided machines get a record and an upgraded status through `tools/registry.py sync`; `python3 tools/registry.py build` refreshes `RESULTS.md`.

## Which public deciders can be used for BB(2,6)

| Source | Usable | Why |
|---|---|---|
| `sligocki/busy-beaver` Code/CPS.py, CTL1-4.py | yes (claims only) | alphabet-general; runs on Python 3.13 although `pyproject.toml` asks for 3.14 |
| `sligocki/busy-beaver` Quick_Sim, Macro_Simulator, Enumerate, Backtracking_Filter | not wrapped yet | see `MIGRATION.md` |
| `bbchallenge/bbchallenge-deciders` RepWL, NGramCPS, FAR (Python reproductions) | **no** (replaced by our own k-symbol versions above) | written for 2 symbols; RepWL on `500014` printed "halting configuration reached", i.e. it misreads the alphabet; FAR hard-codes `range(2)` |
| `bbchallenge/bbchallenge-deciders` bouncers (Rust; replaced by our own `bouncer.py`, see `docs/DECIDERS.md`), backward reasoning (replaced by our own `backward.py`), halting segment, cyclers (Go) | **no** | BB(5)-specific |

## Usage

```
python3 tools/decide.py 500127                       # ladder, tier quick; writes machines/500127/auto/stage2.{json,md} and the certificate
python3 tools/decide.py 500020 --tier standard
python3 tools/decide.py --list --tier quick --jobs 2 --out list/slice_decide_quick.tsv
python3 tools/triage.py 500127 --decide              # stages 0, 1 and 2 together
python3 tools/deciders/ngram_cps.py 500127 3 --hist 12 --lru --cert /tmp/c.json
python3 tools/verify_cert.py 500127
python3 tests/stage2.py                              # soundness tests (about 1 minute)
```

## Stage 2b: RepWL, block CPS, FAR (this directory, added 2026-11)

Each of the three families has its own certificate kind, its own checker module and a soundness argument in the checker's docstring.
`tests/stage2b.py` (random corpus, halting-mutant transplant test, FAR weight semantics, search/checker spec agreement) and
`tests/deciders_contract.py` (controls, corruptions) guard them. Capability numbers measured on the whole list: `docs/DECIDERS.md`
(raw rows `list/catalogue_grid.tsv`, regenerate with `python3 tools/catalogue.py run --set grid --src list`).
The FAR search needs `python-sat`; without it the FAR rungs report UNAVAILABLE and the contract reports SKIP, never PASS.
