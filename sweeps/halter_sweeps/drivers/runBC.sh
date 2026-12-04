#!/bin/bash
cd "$(dirname "$0")"
for s in 0 1; do ../src/hlx T1.txt $s 2 0.04 20 19 "8:30000,18:12345" 1 > B_$s.tsv 2>/dev/null & done; wait
for s in 0 1; do ../src/hlx T2.txt $s 2 0.004 18 17 "8:30000" 1 > C_$s.tsv 2>/dev/null & done; wait
touch BC.done
