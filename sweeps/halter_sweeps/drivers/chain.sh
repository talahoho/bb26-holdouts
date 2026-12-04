#!/bin/bash
# resumable chain: each stage skips chunks already done.  Re-run this script after any break.
cd "$(dirname "$0")"
for st in S2b S2c S3; do python3 -I sweepd.py run $st >> run/log_chain.txt 2>&1; done
echo "CHAIN COMPLETE $(date)" >> run/log_chain.txt
