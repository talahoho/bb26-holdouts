#!/usr/bin/env python3
"""Re-check a stored stage 2 certificate without running any search.  usage: verify_cert.py <id> | <machine.string> <cert.json[.gz]>
Exit code 0 only if the certificate is accepted for the machine string taken from the LIST (or given)."""
import os, sys, json, gzip
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'deciders'))
import tm, checkers

def load(p):
    return json.load(gzip.open(p, 'rt') if p.endswith('.gz') else open(p))

if len(sys.argv) == 2 and sys.argv[1].isdigit():
    mid = int(sys.argv[1]); s = tm.from_list(mid)
    s2 = json.load(open(os.path.join(tm.ROOT, 'machines', str(mid), 'auto', 'stage2.json')))
    p = os.path.join(tm.ROOT, 'machines', str(mid), 'auto', s2.get('cert_file', 'cert_ngram_cps.json.gz'))
elif len(sys.argv) == 3:
    s = tm.validate(sys.argv[1]); p = sys.argv[2]
else:
    sys.exit(__doc__)
ok, msg, st, ver = checkers.check(s, load(p))
print(('ACCEPTED' if ok else 'REJECTED'), s, '-', msg, '[%s]' % ver)
sys.exit(0 if ok else 1)
