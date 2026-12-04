#!/bin/bash
# Resumable queue: S5 (finish pocket, d5/100k) -> S5b (deep setting on all other undecided, reach descending) -> S3b (completeness d5/24k).
# Re-run this script after any interruption; finished chunks are skipped, in-flight chunks are redone.
cd "$(dirname "$0")"
export NS_RUN="$PWD/nrun" FAR_DIR="${FAR_DIR:-$(cd ../.. && pwd)/tools/deciders}"
mkdir -p nrun
for st in S5 S5b S3b; do
  python3 nsweep.py init $st >> nrun/queue.log 2>&1
  python3 nsweep.py run $st --workers 2 >> nrun/queue.log 2>&1
done
echo "QUEUE COMPLETE $(date -u)" >> nrun/queue.log
