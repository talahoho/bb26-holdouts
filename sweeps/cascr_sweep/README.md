# cascr sweep: Cascade window-memo halting search, one setting over every undecided machine

**Status: running (started 2026-12-18); results to be added when all 1,804 chunks finish.**

| | |
|---|---|
| Engine | `src/cascr.cpp` (copy of `tools/cascr.cpp`) |
| Setting | `cascr CODE 1 6 24 18 8 1`: 1 s, fixed radius 8, hashbits 18, chain rule on |
| Input | `results/input.tsv.gz`: 360,745 undecided machines, shuffled seed 20261218, 1,804 chunks of 200 |
| Pilot (not counted) | 2,000 random undecided, 1 s each: radius 8 found 5 halters, radius 10 four, radius 14 three; union 8. The adaptive tournament did worse than fixed radius 8 on the known halters. About 14-18 decisions/hour on 2 cores expected |

Halts only: cascr has no cycle detection. Every halter must be confirmed by another engine before it is counted.

```
./build.sh
python3 sweep.py init
python3 sweep.py run --workers 2    # resumable
python3 sweep.py status
python3 sweep.py collect
```
