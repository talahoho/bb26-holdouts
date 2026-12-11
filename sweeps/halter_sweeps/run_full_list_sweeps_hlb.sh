#!/bin/bash
# Session 1/2 style full-list sweeps with the older batch tools (2 processes via start/stride interleaving).
# usage: ./run_full_list_sweeps_hlb.sh pass1|sweep2|stageA [OUTDIR]
# Parameters follow the workbook 'Sweeps' sheet. Reconstructed from the recorded parameters (the original shell lines were not kept as a script).
# Output: lines per machine; halted machines are reported by the tool (grep the output as in README).  Machine id = line number in the list.
set -e
cd "$(dirname "$0")"; OUT=${2:-run_hlb}; mkdir -p $OUT
[ -f ../../data/holdouts_389503.txt ] || gunzip -k ../../data/holdouts_389503.txt.gz
L=../../data/holdouts_389503.txt
case "$1" in
 pass1)  T=hlb;  A="0.010 18 17 1";;                      # (16,21845), 10 ms, 2^18/2^17
 sweep2) T=hlb2; A="0.008 18 17 2";;                      # (8,30000)+(18,12345), 8 ms each
 stageA) T=hlx;  A="0.004 18 17 16:33333 1";;             # profile stage, 4 ms, config (16,33333)
 *) echo "usage: $0 pass1|sweep2|stageA [OUTDIR]"; exit 2;;
esac
for s in 0 1; do bin/$T $L $s 2 $A > $OUT/$1_$s.out 2> $OUT/$1_$s.err & done
wait; echo "done -> $OUT/$1_*.out"
