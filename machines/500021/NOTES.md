# Machine 500021

`1RB2LA5RB4RA1LA0RA_2LB2LA3RB4LB1LA---`

**Proved (certificate, block-DFA closure: block size 1, count cap 2, modulus 2, history 8+0 runs; 662 automaton states, 20,655 tuples, 6 blocks).** The earlier empirical notes follow. No halt in 1e9 plain steps (span -918..908, width ~1.83 t^(1/3)). Conjectured exact cycle law at left-edge arrivals: C(j,k) -> C(j,k+2) in (k+2e+2)^2-2 steps (e=2^j, k odd <= 2e-1); C(j,2e+1) -> C(j+1,1) in 16e^2+12e-3 steps. Reproduces all 914 left events and 134 fresh cycles (j<=6). Not proved.

* A cycle makes about k/2+j+O(1) right sweeps (`B2R^n`) each followed by B4L / B1L and an A-return built from the loop (A3R A1L A4L)^n (`3^n 1 -> 1 2^n`, 3n steps) and the closer A5R A1L A0R. The prefix is rewritten and shifted one cell left per cycle; at k = 2e+1 the 4-run becomes the new block `1 2^(2e)` and one 4 stays.
* Arrivals e.g. t = 65, 112, 191, 276, 395, 562, 785, 1072, 1373; total time to level j is Theta(8^j).
* Evidence strength: exact on every checked event and fresh configuration; still a conjecture. The scripts that checked it (macro_check.py, offorbit.py) are listed in `reproduce` when migrated.

Not done / open: A Lean proof of the certificate, or of the cycle lemma (nested sweep lemmas, word-level macro map, count-free reachability proof). Halt = B reading 5.