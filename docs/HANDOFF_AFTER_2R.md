# Handoff after stage 2r (2026-11-16): adds to HANDOFF_AFTER_2Q.md (status lines unchanged)

State: **124 Proved, 15 Halts, 362 unknown** of 501. Stage 2r decided nothing: busycoq's RWLAcc, ported (`tools/deciders/rwlacc.py`, tier `rwlacc`, claim kind), made 0 claims on the 362 in 2,582 runs (`list/rwlacc_sweep_2r.tsv`). Full account: `docs/STAGE_2R_PROGRESS.md`.

## New open items (priority order)
1. **Run busycoq's own executable.** `Inductive_inf.v` extracts `./decider` (any states and symbols): Inductive (nested repeaters) and `UBRRBA N "<string>"` (halting). Needs Coq 8.20 + OCaml with `coq-core.kernel`; this session's conda route failed (Coq 8.12 only; Coq 8.20 source build broke on mixed OCaml packages; apt/opam blocked). Try another machine or a prebuilt image; `make` in `busycoq/verify` compiles the framework, `make decider` builds the binary.
2. C++ core for `rwlacc` with big integers (T = 1e8 as in busycoq), block sizes 9 to 30, larger `bmaxT`; log `match_config` successes as near-miss candidates.
3. Port RRBA / UBRRBA (UBRRBA is a halt prover: feeds the halt hunt), LongAcc / LongLoop.
4. Items 0 to 11 of `HANDOFF_AFTER_2Q.md` / `HANDOFF_REMAINING_DECIDERS.md` are unchanged.
