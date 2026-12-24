# Single-machine results (not part of the working holdout list)

The working holdout list is `data/holdouts_389503.txt.gz`, and a machine is decided on it (`data/halters.txt`, `data/nonhalting_proved_*.tsv`, `undecided_current.txt.gz`, the status table) **only if a whole-list sweep decided it**.
A result found by running one machine on its own (hand work, the old 500000-500500 list, pilots) is kept here as a note and is not counted, however well verified.
`tools/build_status.py` does not read this folder; `tests/run.py` checks that nothing here is also counted, and re-checks the certificate.

| Machine | Result | Why no sweep decided it |
|---|---|---|
| 299316 | non-halting, block-DFA certificate (`nonhalting_single_machine.tsv`, `blockdfa_299316.json.gz`) | not a halting question: needs a proof sweep with block-DFA parameters |

A machine moves out of this folder into the data files when a whole-list sweep decides it.
**299234 moved out on 2026-12-24**: the bmmc sweep (`sweeps/bmmc_sweep/`) halts it at exactly 14,824,162,199,562,910 steps (the single-machine count), confirmed by acck b=20 and, in the sweep, the memo-free bmmc replay; `halters_single_machine.tsv` is now empty.
The other eight machines decided earlier by single-machine work (299156, 299163, 299166, 299241, 299245, 299307, 299319, 299356) were re-found by the bmm and hlw sweeps at their known step counts and are counted as results of those sweeps.

## Earlier-work machines on the list (`earlier_work_on_list.tsv`)

The old 501-machine list (ids 500000-500500, commit `4b961e3`, `list/holdouts_500000_500500.txt`) shares 224 machines with the working list. Of the earlier work's 15 halters and 128 non-halting proofs, 16 machines are on it:

| Earlier result | On the working list | Decided by a whole-list sweep | Undecided |
|---|---|---|---|
| halts (15) | 10 | 10 (299156, 299163, 299166, 299234 (bmmc sweep), 299241, 299245, 299290, 299307, 299319, 299356) | 0 |
| non-halting (128) | 6 | 5 (299236, 299286, 299325, 299335, 299352: FAR, ruleset) | 1: **299316** |

All other earlier-work machines are not on the working list. The earlier-proved machines on the list are therefore not a large pool: only 299316 is both earlier-proved and undecided.
