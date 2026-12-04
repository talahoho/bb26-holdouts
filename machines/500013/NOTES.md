# Machine 500013

`1RB4RB5RB4LB3RA0LA_2LB3LA---4LA0RA3LB`

**Halts.** Halts after exactly 3,398,524,063 steps (state B reading 2; head 34,783; 41,897 non-zero cells; span -213..51,443). Confirmed by hashlife, three independent plain C simulators and a natively compiled run of the Lean model. A bounded run of 3e9 steps stopped 4e8 short of the halt.

* Left edge frozen at -213 from step 712,187; the window drifts right; right edge reaches p at n ~ 1.3 p^2 with irregular deviations. In the last 1e5 steps the head sweeps left in ~500-cell stages down to cell 34,783.
* This is the cautionary example for the whole list: a bounded run of 3e9 steps stopped 4e8 steps short of the halt. A no-halt run proves nothing.
* Reproduce: `python3 tests/run.py --slow` (stage 1 halt at exactly 3,398,524,063 steps, about 1 minute). Lean statement `halts` in `proof/BB26_500013.lean` (native_decide over 3.4e9 steps; not run to completion; it parses and elaborates up to the evaluation without errors).

Not done / open: The in-kernel `native_decide` run of `halts` (about an hour in the interpreter) was started, not completed; a rule-level explanation of the halting time (none known).
