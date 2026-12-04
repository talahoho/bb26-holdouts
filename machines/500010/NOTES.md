# Machine 500010

`1RB3LB---4RB5RA4LA_2LA5LA1RA4LB1RB3RB`

**Proved (certificate; 2026-11-05).** A literature-form RepWL certificate (block size 111, exponent threshold 2, 14,594 configs, 1,273 blocks; `auto/cert_repwl3.json.gz`) is accepted by the independent checker `tools/deciders/repwl3_check.py`, so the machine never halts. This is not a Lean proof, and the checker is same-author Python. Re-run: `python3 tools/decide.py 500010 --tier repwl3`; it also closes at b = 111, T = 3 and b = 222, T = 2 (0.4 to 0.6 s each). A simulation of 300,000 real steps (2,832 block crossings) stayed inside the listed configs. The earlier conditional analysis follows.

Conditional (earlier analysis): the block rule Cn n -> Cn (n+1) in 871092+73926n steps for all n would imply non-halting (Lean theorem not_halts_of_rule claimed; source not stored). Rule checked for n<=11 in Lean and by simulation to x=23000. No halt in 8.2e11 steps (hashlife).

* Left part frozen after ~57,741 steps; the window [min, hi] drifts right (min 30,925, hi 63,187 at 3e9). Tape: frozen prefix, W^c with W = `5^38 3 1^2 4^70` (111 cells), an interface counter zone, `(3 1^2)^K`, head.
* Each right extension is a macro-cycle: a leftward zig-zag over `(3 1^2)^K` (15 steps per block), a long return sweep, +2 cells.
* Key empirical fact: R(x+444) - 2R(x+222) + R(x) = 73926 on 18,591 tests; equivalently Cn n -> Cn (n+1) in 871092 + 73926 n steps.
* Halting needs A reading 2; every 2 met so far was read by B moving right (980/980).
* The Lean files (conditional theorem and the local gadget rule) existed in the original repo and are not stored here, so the label is carried over from the project notes and is not reproducible.

Not done / open: Block rule for all n (111 macro-cycles per block, 3 interface phases, a carry creating a new W, zig-zag and return sweeps). Halt = A reading 2. Lean files and accelerators are not stored.
