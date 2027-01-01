# Whole-list sweeps

Oldest first.

| Folder | Sweep | Result |
|---|---|---|
| `halter_sweeps/` | hashlife, Cascade and fresh-parameter halter hunts | 313 halters |
| `nonhalting_far/` | FAR (Python + Glucose), stages S1-S5b | 10,281 proofs |
| `farx_sweep/` | farx d6, d7 | 7,563 proofs |
| `ruleset_sweep/` | rule-set induction | 4,089 proofs |
| `farx2_sweep/` | farx d8 mirrored | 1,956 proofs |
| `bmm_sweep/` | block-macro halting search (24-cell blocks, 17M macro steps) | 1,925 halters, 4 run-away proofs |
| `hlw_sweep/` | batch hashlife, one setting | 2,477 halters, 148 non-halting proofs |
| `cascr_sweep/` | Cascade window memo, radius 8, 1 s | 525 halters |
| `bmmc_sweep/` | block-macro + symbolic excursion memo (b=8, 4e8 macro steps), decides 299234 | 3,050 halters, 34 non-halting proofs |
| `bdfa_sweep/` | tagged block-DFA closure ladder (48 settings), decides 299316 | 31,827 proofs |
| `bdfa2_sweep/` | block-DFA ladder with crossing counters, side parities, head register (70 settings) | 36,871 proofs |
| `bdfa3_sweep/` | block-DFA ladder whose tags store a head register (whole-tape parities and counters, 60 settings) | 7,578 proofs |
| `bdfa4_sweep/` | one-sided pushdown closure over tagged blocks (36 settings) | 6,481 proofs |
| `bdfa5_sweep/` | bdfa4 closure with an exact window in the left history (80 settings) | 1,899 proofs |
| `bdfa6_sweep/` | bdfa5 closure with a late start, block phase and state folding (45 settings) | 1,440 proofs |
| `ind_sweep/` | loop rules and a round map, halting and non-halting (one setting) | 148 halters, 1,066 proofs |

All are complete. Settings, yields and costs are in each folder; the summary is `../docs/RESULTS.md`. Counts quoted inside a sweep's report are as of its date. Each driver skips finished chunks, so a rerun resumes.

Halter sweeps:

```
cd sweeps/halter_sweeps && ./build.sh        # needs g++/gcc with unsigned __int128
python3 sweep.py list                        # stage presets
python3 sweep.py run S5 --workers 4
python3 sweep.py halters                     # flags halters not already known
```

Python FAR sweep (needs `python-sat`):

```
cd sweeps/nonhalting_far
export NS_RUN=$PWD/nrun
python3 nsweep.py init S5b && python3 nsweep.py run S5b --workers 2
python3 verify_certs.py nrun/S5b
```

Add a stage in `stages.json`. farx and rule-set sweeps: see their READMEs.
