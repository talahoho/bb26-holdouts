# Machine 500020

`1RB3RB------3RB0LB_2LA5RB1LB4RB5LA1LA`

**Proved.** Proved non-halting in Lean (never_halts, axioms propext and Quot.sound, compiled here). Word-level macro map with four rules Ra..Rd (exactly 2M+4 steps each), round j+1 is a 4-fold lift of round j, wrap 4j+19 steps. Extension-time closed forms are empirical (exact on 35 events). No halt in 6e10 plain steps (span -17..18).

* Configuration E(w) = left-edge cell `4` (state A) with word w to its right; four rules rewrite the word by its leading symbols. Ra: E(1^(2k+1) 0 Z) -> E(2 (10)^k 2 Z) in 4k+6 steps; Rb: E(1^(2k+2) 2 Z) -> E(2 1 (01)^k 1 Z) in 4k+8; Rc: E(2 1^(2k+1) 0 Z) -> E((10)^(k+1) 2 Z) in 4k+8; Rd: E(2 1^(2k) 2 Z) -> E(1 (01)^k 1 Z) in 4k+6.
* Round j has 4^(j+1)-1 events and costs 8(4^(j+1)-1) event-steps (checked j<=7 at word level); round start E_j = 17+32(4^j-1)/3+j (exact for j<=9).
* Lean (`proof/BB26_500020.lean`, 375 lines): sweeps RP, SA2, SB2; Ra..Rd; Wrap; Vw, VN, Block, Lift, Round, orbit, never_halts. The left list stays [] so no padding relation is needed.
* Reproduce: `cd machines/500020/proof && lean BB26_500020.lean`.

Not done / open: Optional: Lean proofs of the extension-time closed forms.
