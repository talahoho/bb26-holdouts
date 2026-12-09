#!/bin/bash
# Whole-list sweep queue (2026-12-08). Each sweep is ONE parameter setting run over EVERY still-undecided machine.
# Resumable: every step skips finished chunks, so after any restart just run this again.
cd "$(dirname "$0")"
while pgrep -f "ruleset_sweep/sweep.py run" >/dev/null; do sleep 60; done   # do not start a second copy of a running sweep
python3 ruleset_sweep/sweep.py run --pass rs1 --workers 2 --secs 1.0 --chunk 500        # sweep 1: rule-set induction, 371,346 machines
python3 farx2_sweep/sweep.py run --setting f8m --workers 2                              # sweep 2: farx d8 mirrored, seed 2
