#!/bin/bash
# every 20 min: tar the small state (outputs, journal, certs) to nrun_backup.tgz (atomic)
cd "$(dirname "$0")"
while true; do sleep 1200; tar czf nrun_backup.tgz.tmp nrun/*/out_*.tsv nrun/*/certs_*.gz nrun/*/meta.json nrun/journal.log stages.json 2>/dev/null && mv nrun_backup.tgz.tmp nrun_backup.tgz; done
