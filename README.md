# bb26-holdouts

Deciding the machines of the 389,503-machine BB(2,6) holdout list (2 states, 6 symbols): whole-list sweeps, their results, the tools, and what to try next.

**The working holdout list contains only results of whole-list sweeps.** A machine counts as decided only if a sweep over the whole list decided it. Single-machine results (hand work, the old 500000-500500 list, pilots) are kept in `data/single_machine/` and are not counted.

## Status (2026-12-21)

| Class | Machines |
|---|---|
| Halts (found by simulation) | 5,240 |
| Non-halting, certificate accepted by an independent checker | 24,041 |
| **Undecided** | **360,222** |

## Layout

| Path | Contents |
|---|---|
| `data/` | the list, halters, proof lists, certificates, per-machine status, tape-growth classes (see `docs/RESULTS.md`); `data/single_machine/` results not counted |
| `sweeps/` | one folder per whole-list sweep: driver, report, results |
| `tools/` | simulators and halt-hunting engines (`cyc.c`, `hl2.cpp` and `bmm` also detect run-aways, in-place and translated cycles with checked certificates, `cycler_check.py`); `tools/deciders/` non-halting deciders and their checkers |
| `tests/` | soundness tests for deciders, checkers, engines and data |
| `docs/` | [RESULTS](docs/RESULTS.md), [LESSONS](docs/LESSONS.md), [TOOLS](docs/TOOLS.md), [AVENUES](docs/AVENUES.md) |

**Machine id = 1-based line number in `data/holdouts_389503.txt.gz`.**

A machine string looks like `1RB3RB---0LB5LA5RA_2LA4LB4LA5RA1RB4RB`: two rows (states A and B), six transitions each, `wDs` = write `w`, move `D`, go to state `s`; `---` halts. Start state A on a blank tape. Step counts exclude the halting transition.

## Quick start

```
python3 tools/decide.py 1234                  # decider ladder on one machine (output in runs/1234/)
python3 tools/profile.py 1234 --budget 1e9    # simulate it: growth class, edge laws, snapshots
python3 tools/build_status.py                 # rebuild status table after adding results
python3 tests/deciders_contract.py            # cheap decider self-tests
python3 tests/run.py                          # all tests (over 10 minutes)
```

Needs `gcc`, `g++`, Python 3; the FAR decider needs `python-sat`.
