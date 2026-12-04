# Machine 500007

`1RB1LA3RB4RB5LB2LA_2LA0RA3LA1LB---3RA`

**Empirical.** No halt in 1.81e10 plain steps (width 121,712). Left edge n ~ 1.2 w^2; right extension times 1, 6, 17, 58, 177, 426, 1079, 2764, 7071, 18592 (ratio ~2.8, no clean recurrence). No rule.

* No halt in 1.81e10 steps of plain C (width 121,712). Left edge n ~ 1.2 w^2 (left times 3, 12, 23, 48, 67, 84, 107, ...). Right edge: only 23 extensions, times 1, 6, 17, 58, 177, 426, 1079, 2764, 7071, 18592, ratio ~2.8.
* Tape at right extensions: a list of `0 3^a 4 1^b` blocks that contains earlier tapes as substrings; the left region has several periodic zones (periods 6, 10, 12) with irregular phases.
* The period-2 accelerator (not stored) gains almost nothing here (3e7 steps in 30 s). Nothing established beyond the profile; a bounded Lean check to 3e7 steps existed in the original repo (not stored).

Not done / open: Any rule at all; a general-period accelerator (the period-2 macro machine gains almost nothing). Halt = B reading 4.
