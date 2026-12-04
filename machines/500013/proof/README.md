# Lean proof notes for 500013 (copied from project doc claude/machines/BB26_500013.lean.md)

# BB26_500013.lean

Lean 4.15.0, core only. Save the code block as `BB26_500013.lean` and run `lean BB26_500013.lean` (about an hour: `native_decide` runs 3.4e9 steps in the interpreter). The halting statement is computation-verified (`Lean.ofReduceBool`), not kernel-checked; a natively compiled run of the same model (`native_check/Check13.lean`) confirms it in 8.5 minutes.
