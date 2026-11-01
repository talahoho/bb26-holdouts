# Machine 500005
`1RB4RB5RB0LB1RA---_2LB1RB3RB2LA3RB3RB`

Source: claude/README.md and claude/build.py. Halt is state A reading 5. No halt in 3e9 steps.

## Block rule
`Cj j` = state A, head on a blank cell, tape to its right `2 2 2 (0 2)^(2j-2) 2`. `Cj j` -> `Cj (j+1)` in exactly 17*4^j - 5 steps (simulation exact j = 1..9; Lean-checked j <= 8). 15 steps from the blank tape reach `Cj 1`. Left-extension times n_j = (17*4^j - 15j - 8)/3 (matches all 14 observed).

## Word-level model (wm.py, validated j = 1..9)
The tape is a {0,2}-word W with a sentinel cell c in {1,4,3} on its left.
- Entry state B: `2^k 0 w` -> `2^(k mod 2) (0 2)^(k div 2) 2 w` in 2k+1 steps, exit B if k even, A if k odd (brute force on small words).
- Entry state A: k odd >= 3: `2^k 0 w` -> `2^3 (0 2)^(m-2) 0 2 2 w` (k = 2m+1) in 2k+3 steps, exit A; k = 1 handled with +6 steps; k even halts (never occurs on the orbit).
- Sentinel automaton on (c, exit state) as stated in the README.
- One round (j >= 2, exact j = 2..9): B * Q^((4^j-4)/3) * B^(4^j) * Q^((2*4^j+1)/3) * B'. The B-phase is a base-4-spread binary counter, increments (2*4^v+1)/3.

## Evidence and status
Lean (claimed, file not stored): conditional theorem (rule for all j implies never halts) plus the bounded check j <= 8 with native_decide. Partial formal, basis lean-missing.

## Not done
TM-level lemmas for the B-op/A-op sweeps and the word-level orbit theorem; the 500020 proof is a possible template. Scripts and Lean not stored.
