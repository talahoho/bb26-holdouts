#!/bin/bash
# resumable: re-run after any break
cd "$(dirname "$0")"
export SWEEP_RUN="$PWD/run5"
python3 -I sweepd5.py run S5 >> run5/log_S5.txt 2>&1
echo "S5 COMPLETE $(date)" >> run5/log_S5.txt
