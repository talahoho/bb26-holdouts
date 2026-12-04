# Recipes for behaviour extraction (stage 3) and Lean proofs (stage 4)

Condensed from the old project guide; each recipe names the machine it came from. The proved machines are the templates: files `machines/<id>/proof/BB26_<id>.lean`.

## Triage by tape-growth exponent (from the stage 1 profile)
| Observation | Class guess | First move |
|---|---|---|
| width ~ log t, extension times x2..x4 per extension | counter (500019, 500020, 500023) | word-level macro map on the word right of the left-edge cell; look for block-lift rounds (500020) |
| width ~ t^(1/3), exact cubic edge laws | cubic bell (500009, 500014, 500015; 500021 candidate) | decode one round into sweep lemmas; Lean template 500014 (simplest) or 500015 (mixed periodic word) |
| width ~ sqrt t | bouncer or bouncer+counter (500006, 500010, 500016, 500022) | run n-gram CPS with history / bouncer-type deciders; log the tape at each long-sweep end |
| compact tape, doubling then overflow | shift-overflow counter (500017) | return map on the block lengths (a,b) |
| very narrow tape (500018, ~55 cells at 1e11) | recursive counter with a gate | list head visits at the tape end whose tape is a clean word; first-return map from fresh clean words |

## Extraction recipes
* **Fit first, exact from the first events?** Log edge-extension times; fit polynomials/exponentials. If the fit is exact from the first events and the tape at each extension is one parametrised word (500014: `5^(p-1) 1^(2p-1)`; 500015: `0 3^q (22323)^(q-3) 2`), go straight to Lean (one session each).
* **Left-edge event tables** (500020, 500021): print the tape at every left-edge arrival in run-length form with the time since the previous arrival. Simple word pattern plus polynomial inter-arrival times (constant second differences) gives the cycle law; validate it on hand-built configurations for every small parameter (500021 `offorbit.py`), comparing head-relative.
* **2-adic gaps** (500019: 3n+4+3*4^v2(n-1)): a binary counter whose carries re-run the machine on a blank sub-tape ("replay"). Prove by strong induction on the carry length and state a step-count-free reachability relation (`Rch`); exact time laws stay empirical.
* **Log-width tapes with x4 extension times** (500020): rules found by exhaustive checking over short words (`wordcheck.py`), then round j+1 is a 4-fold lift of round j; Lean: induction over rounds on a lift lemma over n-fold word steps (`VN`). No padding relation when the left list stays `[]`.
* **Gates** (500012 parity, 500018 even-b, 500023 "no 1 right of the head"): build the nearest halting words off the orbit and record the invariant that excludes them; a transition-usage histogram shows which transitions are rare carries; for a Collatz-like gate model it probabilistically before trusting it.
* **Decoding recipe** (500015): print the tape at every head turn in a small alphabet with sweep-toggled pairs shown as upper/lower case (`tt.py`); per-bounce costs are then linear in the bounce index.

## Lean recipes (Lean 4.15.0, core only, no Mathlib)
* Templates: 500014 (`Cyc`/`Pair`/`Chain`, simplest), 500015 (`AR`/`AL` list-model sweeps, `bounce`/`chain`/`end*`), 500019 (counter word `LA`, `Rch`, replay, zero-padding orbit `PdL`), 500020 (`Vw`/`VN`/`Block`/`Lift`/`Round`), 500009 (three nested levels with parity exits). Conditional pattern: 500011, 500012 (`not_halts_of_rules`: rules for all parameters imply non-halting).
* Always generate the `delta` from the machine string and check it with `tools/leancheck.py`; validate every lemma statement on a list-model script before writing Lean; check the Lean `runN` against plain C at a few step counts; mutate one transition and confirm the proof breaks.
* State count-free reachability theorems first; prove exact time laws second. Use `native_decide` only for bounded checks and declare it in the record.
* Sweep lemmas for an arbitrary list of cells with an involutive cell map (500015) handle mixed periodic words by one induction. `mkR l r s := ⟨l,(hd r).1,(hd r).2,s⟩` / `mkL` avoid case splits on the head. Use `rw [← blk_snoc]`-style lemmas rather than `simp` on recursive word definitions; avoid `simp [rep]` on a recursive `rep` (use `rep_succ`). For nonlinear arithmetic `simp only [Nat.mul_add, Nat.add_mul, Nat.pow_succ, ...] <;> omega` beats plain `omega` (the `nl` macro in 500019). When a transitive lemma on an inductive relation gives odd type errors, destructure with `| @cons n' a' b' c' hv _ ih =>` (500020 `VN.trans`).
* Toolchain: release tarball `lean-4.15.0-linux.tar.zst` from github.com/leanprover/lean4; unpack with python `zstandard` (there may be no `zstd` binary). A native compile (`lean -c` + `leanc`) is a fast cross-check for huge halting claims (500013: 8.5 min vs about 1 h).
