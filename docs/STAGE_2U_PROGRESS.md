# Stage 2u (2026-11-19): `hl3`, hashlife with free tree shape (leaf size B, branching r, separator cells s)

Summary of the project note `claude/STAGE_2U_PROGRESS.md` (the full tables stay in the project). Tools: `tools/hl3.cpp`,
`tools/hl3_sweep.py`, `tools/hl3_validate_exits.py`, `tools/ext_plain.c`. The two Python drivers expect `list.txt`, `prior.tsv`
and the binaries `hl3`, `hl2`, `ext` in the working directory.

* Result: no across-the-board gain over `hl2`. At equal configuration count `hl3` is slightly worse (-0.19 orders of magnitude of reach,
  median, held out). It adds portfolio diversity: >= 1 order on 3 of 60 machines; above the recorded best by >= 1 order on 6 of 362.
* No new halt on the 362 undecided slice machines (5 shapes x 2 s). Best shapes: leaf B up to 8 and branching r = 5 to 8, e.g. (8,8,0), (4,5,0), (5,7,0).
* Validation then: 607 root-exit step counts against plain C, 0 mismatches. Re-checked when copied here (2026-12-04): 33 exits on 4 machines,
  0 mismatches; 500013 re-found halting at exactly 3,398,524,063.
* Open: add the best shapes to the hunt portfolio; longer runs on 500196, 500024, 500083, 500366.
* Not yet run on the 389,503 list.
