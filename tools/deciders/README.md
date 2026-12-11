# Deciders

What each file does and how it performs: `../../docs/TOOLS.md`.

| Support file | What |
|---|---|
| `macro.py` / `macro_ref.py` | block macro machine: search-side / checker-side implementation (no search imports the latter) |
| `checkers.py` | dispatches a certificate to its checker by `kind` |
| `plugins.py` | decider registry and the contract every decider must satisfy |
| `controls.py` | fixed machines with known behaviour used by self-tests and tests |

## What "proved" rests on

Each checker is separate code from its search and states its soundness argument in its docstring. Tests add: no machine that halts is ever proved (random halting corpora), certificates are rejected for mutated machines and after corruption, and invariants hold along real runs. A checker is still same-author Python, not a Lean proof.

## Adding a decider

1. Write the search. If it can prove non-halting, write an **independent** checker (separate small module, argument in the docstring). Without a checkable object it is a claim (`kind = 'claim'`) and can never give a proof.
2. Add a `Decider` subclass in `plugins.py`: `name`, `version` (bump on behaviour change: it is part of the cache key), `kind`, `run(string, **params)`, for proof deciders `check` and `corruptions`, and `selftests()`.
3. `selftests()` needs at least one positive and one negative control (a halting machine). Keep each under a few seconds.
4. Register it in `REGISTRY` and add rungs to `TIERS` in `../decide.py`.
5. Run `python3 tests/deciders_contract.py`.
6. Pilot on random undecided machines before writing a sweep.
