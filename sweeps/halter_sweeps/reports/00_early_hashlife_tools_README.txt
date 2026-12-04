Hashlife sweep tools (session scratchpad copies; nothing here was saved to the project)

Engine: all three batch tools (hlb, hlb2, hlx) embed the engine code of the project's claude/tools/hl2.cpp (unbounded two-sided hashlife for k-symbol
Turing machines, hash-consed tree, adaptive root level, copying GC, u128 step counts). Only main()/run wrapper changed, plus a more frequent time check
(every 256 calls instead of 16,384) so millisecond budgets are honoured. The original hl2.cpp stays in the project at claude/tools/hl2.cpp; it is not
duplicated here. No other project simulator (fast.c, acck, casc, plaink) was used.

Build (all):  g++ -O3 -march=native -o hlb hlb.cpp ; same for hlb2.cpp, hlx.cpp ;  g++ -O3 -march=native -o cfgchk cfgchk.cpp (needs hlb.cpp alongside)
              gcc -O3 -o plain plain.c ; gcc -O3 -o plain2 plain2.c
Note: cfgchk.cpp does  #include "hlb.cpp"  (renames its main), so build it in the same directory.

hlb    LIST START STRIDE SECS MB HL NCFG        stops at first halt; configs (level,phase): (16,21845) (12,40000) (16,1000) (10,60001) (14,65000) (16,50000)
hlb2   same args; configs (8,30000) (18,12345) (20,50001) (14,8000) (12,2222) (16,33333) (10,47000) (18,55555) (13,17000) (20,3000) (9,62000) (15,26000); also prints halting state/symbol
hlx    LIST START STRIDE SECS MB HL CFGS [stop=1]   CFGS like 16:21845,8:30000 ; per-run features (reach, level, nodes, GCs, calls, hits, time, reach at 25%/50%)
cfgchk LIST SECS MB HL                          LIST lines = machine codes (anything after a space ignored); prints step count per 6 configs ('?' = no halt in time)
plain  CODE CAP                                 plain tape simulator, 64M-cell tape; prints HALT steps=N / TAPEOUT / CAP
plain2 CODE CAP                                 same with a 4G-cell tape (needs lots of virtual memory; calloc is lazy)
Machine code format: e.g. 1RB2LA---5RB5LB3LA_1LB1RA3RB4RB0LB4LB  (per state: 3 chars per symbol write/dir/next; '---' = halt).
List: MB = log2 node table size, HL = log2 memo table size. Step count excludes the halting transition.
