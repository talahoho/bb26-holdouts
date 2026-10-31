# Machine 500127 (list line 128)

`1RB1LB4LB5RB1LA0LA_2LA0RA3RB5RB3RA---`  (halting cell: B reading 5)

**Status: Proved non-halting by a decider certificate** (README table, first row). The certificate is checked by `tools/deciders/certcheck.py`, which shares no code with the search. Caveats are below; read them before relying on it.

## What was found (stage 2, 2026-10-31)

* Found by the **quick** ladder of `tools/decide.py` on the whole list: the 9th and last quick rung, n-gram closed position set with n = 3 and a per-cell LRU history of all (state, symbol) pairs executed on the cell. Rungs 1 to 8 (plain n = 2, 3, 4; fixed history 1 and 2; LRU n = 2) fail, so the history is what makes the proof work.
* Certificate: 153 augmented symbols, 426 left and 367 right 3-grams, 3,962 abstract contexts, no halting context. Stored in `auto/cert_ngram_cps.json.gz`; re-check with `python3 tools/verify_cert.py 500127`.
* Independent confirmations:
  * Ligocki's CPS (`sligocki/busy-beaver` at the pinned commit, `--max-block-size 6 --lru-history`) also reports "Proven Infinite". Different code, different author; its proof object is not checked by us.
  * The earlier history-free tool (`tools/legacy/ngramcps_v0.py`) is inconclusive for n = 2, 3, 4, as expected.
  * Consistency of the certificate with a real run: during the first 3e6 steps (sampled every 997 steps) every 3-gram of both half-tapes lies in the certified sets (0 violations; final span -216..565).
* Stage 1 (1e9 steps): no halt, width ~ t^(1/3) (a cubic-bell-like profile), simulators agree.

## Caveats (what this is not)

* The search and the checker were both written in the same session by the same assistant. The checker is about 70 lines, its argument is in its docstring, and it is exercised by `tests/stage2.py` (accepts 368 random certificates, rejects dropped n-grams, a missing blank n-gram, a truncated alphabet, a wrong n and a wrong machine, and no halting machine of 150 random ones is ever proved). It is not a Lean proof and has not been reviewed by anyone else. A Lean checker for this certificate format is the obvious way to make the label unconditional (see `MIGRATION.md`, gap G1).
* The LRU-history augmentation is part of the claim: the augmented machine simulates the original step for step, so non-halting of the augmented machine gives non-halting of the original. This argument is in `tools/deciders/ngram_cps.py` and `certcheck.py` and is not formalised.
* Whether 500127 is already decided in the community's current list is not checked (the list has shrunk since the 870,085-machine version; see `MIGRATION.md`, gap G11).

## Not done

No behaviour extraction (stage 3): the machine is a decided non-halter with a cubic-bell-looking profile, but no rule, law or Lean proof of its behaviour was attempted. It is not registered in the project's master index (`build.py` etc. are not migrated yet).
