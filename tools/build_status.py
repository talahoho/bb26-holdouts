#!/usr/bin/env python3
"""Rebuild data/machine_status_389503.tsv.gz and data/undecided_current.txt.gz from the list, the halter list and the proof lists.

Inputs in data/:  holdouts_389503.txt.gz, halters.txt (machine_id machine_code steps, with header), halters_certified.tsv
(halting certificates without an exact step count) and every
nonhalting_proved_*.tsv (machine_id, machine_code, stage, checker).  To add results, append to those files (or add a new
nonhalting_proved_<name>.tsv) and run this.  The reach_log10 and deepest_far_stage columns are carried over from the
existing table.  A machine that is both a halter and proved non-halting stops the build."""
import gzip, os, sys, glob, collections

H = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
codes = [l.strip() for l in gzip.open(H + '/holdouts_389503.txt.gz', 'rt') if l.strip()]
halt = {l.split()[1]: l.split()[2] for l in open(H + '/halters.txt').read().splitlines()[1:] if l.strip()}
# halters proved by a checked certificate whose exact step count is not known (columns: see the header)
for l in open(H + '/halters_certified.tsv').read().splitlines()[1:]:
    q = l.split('\t')
    assert codes[int(q[0]) - 1] == q[1] and q[1] not in halt, 'bad row in halters_certified.tsv: ' + l
    halt[q[1]] = 'certified, final exponent 10^%s' % q[4]
proved = {}
for fn in sorted(glob.glob(H + '/nonhalting_proved_*.tsv')):
    for l in open(fn).read().splitlines()[1:]:
        if l.strip():
            q = l.split('\t')
            assert codes[int(q[0]) - 1] == q[1], 'id and code disagree in %s: %s' % (fn, l)
            proved[q[1]] = q[2]
both = set(halt) & set(proved)
assert not both, 'UNSOUND: halter also "proved" non-halting: %s' % sorted(both)[:5]
p = H + '/machine_status_389503.tsv.gz'
old = {}
if os.path.exists(p):
    for l in list(gzip.open(p, 'rt'))[1:]:
        q = l.rstrip('\n').split('\t'); old[q[1]] = (q[4], q[5])
cnt = collections.Counter()
und = []
with gzip.GzipFile(p + '.tmp', 'wb', mtime=0) as o:
    o.write(b'machine_id\tmachine_code\tstatus\tdetail\treach_log10\tdeepest_far_stage\n')
    for i, c in enumerate(codes, 1):
        if c in halt: s, d = 'HALTS', halt[c]
        elif c in proved: s, d = 'NONHALT_PROVED', proved[c]
        else: s, d = 'UNDECIDED', ''; und.append('%d\t%s\n' % (i, c))
        cnt[s] += 1; r = old.get(c, ('', ''))
        o.write(('%d\t%s\t%s\t%s\t%s\t%s\n' % (i, c, s, d, r[0], r[1])).encode())
os.replace(p + '.tmp', p)
with gzip.GzipFile(H + '/undecided_current.txt.gz', 'wb', mtime=0) as o:
    o.write(''.join(und).encode())
print(dict(cnt))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import multi_undefined_halters as _mu
_miss, _bad = _mu.problems()
if _miss or _bad:
    print('WARNING: update data/halters_multi_undefined.tsv: run tools/multi_undefined_halters.py check / add', _miss[:5], _bad[:5])
