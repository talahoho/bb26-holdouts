#!/usr/bin/env python3
"""Re-check a stored certificate without running any search.  usage: verify_cert.py <line number | machine.string> <cert.json[.gz]>
Exit code 0 only if the certificate is accepted."""
import os, sys, json, gzip
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'deciders'))
import tm, checkers

def load(p):
    return json.load(gzip.open(p, 'rt') if p.endswith('.gz') else open(p))

if len(sys.argv) != 3:
    sys.exit(__doc__)
s = tm.from_list(int(sys.argv[1])) if sys.argv[1].isdigit() else tm.validate(sys.argv[1])
p = sys.argv[2]
ok, msg, st, ver = checkers.check(s, load(p))
print(('ACCEPTED' if ok else 'REJECTED'), s, '-', msg, '[%s]' % ver)
sys.exit(0 if ok else 1)
