# Stage 2 deciders

| File | What | Status of results |
|---|---|---|
| `ngram_cps.py` | n-gram closed position set, any alphabet, optional per-cell history (fixed h or LRU). Writes a certificate | **Proved** if `certcheck.check` accepts |
| `certcheck.py` | independent checker for those certificates; shares no code with the search | the only thing that can turn a result into Proved |
| `external.py` | pinned wrappers for Ligocki's `CPS.py` and `CTL1..4.py` (fetched on demand into `.cache/ext/`, MIT) | **Claimed** only |
| `../decide.py` | the ladder (`quick`, `standard`, `deep`), caching, `--list` batch mode, soundness guards | |
| `../verify_cert.py` | re-check a stored certificate, no search | |
| `../legacy/ngramcps_v0.py` | the project's earlier history-free tool, kept for regression (hash-identical to the project copy) | |

## Soundness argument (what `Proved` rests on)

Cells carry an augmented symbol (value, history). The history of a cell is updated when the head leaves it (last h executed (state, read) pairs, or the h most recent distinct ones for LRU); it never influences what the machine does, so the augmented machine simulates the original step for step. The certificate gives sets SL, SR of n-grams. An abstract context is (state, head symbol, the n-1 cells to the left, the n-1 cells to the right, read outward). If the start context is covered, every context reachable by the transition rules stays inside SL / SR (a step creates at most one new n-gram, and the checker requires it to be listed), and no reachable context reads a halting transition, then no real run reaches a halting transition. The blank background is covered by requiring the n-gram of n blanks in SL and SR.

## Which public deciders can be used for BB(2,6)

| Source | Usable | Why |
|---|---|---|
| `sligocki/busy-beaver` Code/CPS.py, CTL1-4.py | yes (claims only) | alphabet-general; runs on Python 3.13 although `pyproject.toml` asks for 3.14 |
| `sligocki/busy-beaver` Quick_Sim, Macro_Simulator, Enumerate, Backtracking_Filter | not wrapped yet | see `MIGRATION.md` |
| `bbchallenge/bbchallenge-deciders` RepWL, NGramCPS, FAR (Python reproductions) | **no** | written for 2 symbols; RepWL on `500014` printed "halting configuration reached", i.e. it misreads the alphabet; FAR hard-codes `range(2)` |
| `bbchallenge/bbchallenge-deciders` bouncers (Rust), halting segment, backward reasoning, cyclers (Go) | **no** | BB(5)-specific |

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
