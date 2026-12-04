# Machine 500018

`1RB2LA---4RB3RA4LB_1LB1RA3LB4LA5RB3LB`

**Empirical.** No halt in 1e11 plain steps (span -2..52, left edge frozen from step 28). Clean words `1 3^a 4 5^b`: phases start at a0 = 4, 10, 22, 40 and end in `4 5^b`, b = 7, 19, 37 = 3k(k+1)+1 (observed k<=3). Nearby fresh words halt (`1 4 5^b 1`, b even, in 3b+10 steps), so non-halting rests on an unproved invariant.

* The head at the right end sees the clean word `1 3^a 4 5^b 1^c`. Phases: (4,0)@50, (4,3), (0,7); (10,0)@542, ..., (0,19); (22,0)@62,778, ..., (0,37); (40,0)@145,504,278, ...
* From (10,3q) the next stop has times growing x4 per q and behaves like an offset-18 copy of itself (q = 6..9 copies q = 0..3); for generic (a,b) the return map is chaotic.
* The halting boundary is the key risk: fresh nearby words halt, so the orbit keeps an arithmetic invariant (compare the parity gate of 500012, where the map is explicit) that is not proved.
* Phase times grow 10.8x, 116x, 2,318x, so phase 5 is out of reach of plain C.

Not done / open: Recursion for the return leg from (10,3q); the invariant excluding the halting words (a=0, c=1, b even; (a,0) with a<=2); the phase law for all k; phase 5 needs a rule-based accelerator (~15 h of plain C). Halt = A reading 2.
