# Per-machine record (`machines/<id>/result.json`)

One file per machine, the single source of truth for what is claimed about it. `RESULTS.md` is generated from these files by `tools/registry.py build`; never edit `RESULTS.md` by hand. `tools/registry.py validate` checks the rules below and runs in `tests/run.py`.

```json
{
  "id": 500014,
  "string": "1RB3RB---0LB5LA5RA_2LA4LB4LA5RA1RB4RB",
  "origin": "slice",
  "status": "Proved",
  "basis": "lean",
  "summary": "one or two sentences: what is established, with the key numbers",
  "class": "short descriptive class, plain words (the standard taxonomy label lives in data/std_classes.json)",
  "facts": [
    {"claim": "X(p) -> X(p+1) in exactly 6p^2+6p+5 steps for all p", "kind": "theorem|exact-law|observation|negative",
     "support": "lean:round | exact on 5,869 events of a 1.5e10-step run | ...", "proved": true}
  ],
  "runs": {"max_steps": 15000000000, "halted": false, "span": [-1000, 2000], "tool": "tools/fast.c"},
  "lean": {"file": "proof/BB26_500014.lean", "theorem": "never_halts", "axioms": ["propext", "Quot.sound"],
           "native_decide": false, "compiled_with": "lean 4.15.0", "compile_secs": 6},
  "reproduce": [{"cmd": "cd machines/500014 && python3 scripts/law_check.py ...", "checks": "what it shows", "verified": "ran 2026-10-31 | not run"}],
  "open": "what is NOT done (never empty for anything below Proved)",
  "source_docs": ["project: claude/machines/FINDINGS_500014.md"]
}
```

## Rules

* `status` is one of the README labels: `Proved`, `Conditional`, `Partial formal`, `Empirical`, `Bounded`, `Halts`, `Profile only`.
* `basis` (what the label rests on): `lean` (a Lean file in this repo, compiled here), `lean-missing` (a Lean proof is claimed in the project notes but the source is not available, so it cannot be reproduced here), `certificate` (a decider certificate accepted by `certcheck`), `simulation` (halt confirmed by simulators), `none`.
* `Proved` requires `basis` of `lean` or `certificate`. A `lean-missing` machine keeps the label of the project notes but `RESULTS.md` marks it unverified here.
* `string` must equal the list line for `origin: "slice"` (ids 500000..500500, `tools/tm.py`). `origin: "full-list"` (ids 1 and 188190) means the machine is from the 870,085 list, which is not in this repo; the string was copied from the project documents.
* If a `lean` block exists, the file must exist, its `delta` must equal the machine string (`tools/leancheck.py`), and it must contain no `sorry`. `native_decide` use must be declared.
* No hand-assigned difficulty scores are kept (the project's S/G/I/D/F/R/C grades were opinion, not a result).
* Dates: write absolute dates. Numbers: copy them from the source documents, do not recompute from memory.
* Decider output (`auto/stage2.json`) is merged by `tools/registry.py sync`; do not hand-copy it.
