#!/usr/bin/env python3
"""Aggregate the farx sweep (complete or partial) and publish the lists.
  python3 report.py            writes sweeps/data/nonhalting_proved_farx.tsv, sweeps/data/undecided_current.txt.gz,
                               rebuilds sweeps/data/machine_status_389503.tsv.gz and writes farx_sweep/REPORT.txt
Counts only proofs made by this sweep (results/); pilot proofs are never included."""
import os, sys, json, gzip, glob, time, subprocess, collections
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
sys.path.insert(0, HERE)
import sweep

M = sweep.machines(); chunks = [M[i:i + sweep.CHUNK] for i in range(0, len(M), sweep.CHUNK)]
reach = {}
with gzip.open(os.path.join(HERE, 'input_status.tsv.gz'), 'rt') as f:
    next(f)
    for l in f:
        p = l.rstrip('\n').split('\t'); reach[int(p[0])] = float(p[4]) if p[4] else None
BANDS = [('<8', 0, 8), ('8-9', 8, 9), ('9-10', 9, 10), ('10-11', 10, 11), ('11-12', 11, 12), ('12-14', 12, 14), ('>=14', 14, 999)]
def band(i):
    r = reach[i]
    return 'none' if r is None else next(n for n, a, b in BANDS if a <= r < b)
proved = {}; L = []; tab = collections.defaultdict(lambda: collections.Counter()); decided_run = {}
for p, args in sweep.PASSES:
    st = collections.Counter(); files = glob.glob(os.path.join(sweep.RES, p, 'c*.json')); idsrun = 0
    for f in sorted(files):
        s = json.load(open(f)); k = s['chunk']
        certs = sweep.certs_of(p, k)
        assert len(certs) == s['proved']
        st['n'] += s['n']; st['proved'] += s['proved']; st['rej'] += len(s['rejected']); st['noaut'] += len(s['no_automaton'])
        st['limit'] += s['limit']; st['cpu'] += s['cpu']
        skip = set()
        for q, _ in sweep.PASSES:
            if q == p: break
            skip |= {r['id'] for r in sweep.certs_of(q, k)}
        for i, c in chunks[k]:
            if i not in skip: tab[(p, band(i))]['n'] += 1
        for r in certs:
            assert r['id'] not in proved
            proved[r['id']] = (r['code'], p); tab[(p, band(r['id']))]['p'] += 1
    L.append((p, args, len(files), st))
halters = {l.split()[1] for l in open(os.path.join(DATA, 'halters_313.txt')).read().splitlines()[1:]}
assert not halters & {c for c, _ in proved.values()}, 'a known halter was "proved": unsound'
with open(os.path.join(DATA, 'nonhalting_proved_farx.tsv'), 'w') as f:
    f.write('machine_id\tmachine_code\tstage\tchecker\n')
    for i in sorted(proved):
        f.write('%d\t%s\tfarx-%s\tOK\n' % (i, proved[i][0], proved[i][1]))
subprocess.run([sys.executable, os.path.join(HERE, '..', 'build_status.py')], check=True, capture_output=True)
und = 0
with gzip.open(os.path.join(DATA, 'undecided_current.txt.gz'), 'wt') as o, gzip.open(os.path.join(DATA, 'machine_status_389503.tsv.gz'), 'rt') as f:
    next(f)
    for l in f:
        q = l.split('\t')
        if q[2] == 'UNDECIDED': o.write('%s\t%s\n' % (q[0], q[1])); und += 1
tot = len(chunks)
complete = all(n == tot for _, _, n, _ in L)
out = ['FARX SWEEP over the 378,909 undecided machines of the 389,503 list',
       'status: %s   generated %s UTC' % ('COMPLETE' if complete else 'PARTIAL (still running or interrupted)', time.strftime('%Y-%m-%d %H:%M', time.gmtime())),
       '', 'new non-halting proofs (certificate accepted by far_check.py): %d' % len(proved),
       'undecided now: %d   (389,503 - 313 halters - 10,281 earlier FAR - %d farx)' % (und, len(proved)), '',
       'pass  settings                                              chunks    machines   proved   yield   rejected  no-automaton  core-h  proofs/core-h']
for p, args, n, s in L:
    out.append('%-5s %-52s %4d/%d %10d %8d %6.2f%% %9d %13d %7.1f %10.0f' % (p, ' '.join(args), n, tot, s['n'], s['proved'],
               100 * s['proved'] / max(s['n'], 1), s['rej'], s['noaut'], s['cpu'] / 3600, s['proved'] / max(s['cpu'] / 3600, 1e-9)))
out += ['', 'yield by earlier hashlife reach (log10 steps); proved / run', 'band    ' + ''.join('%22s' % p for p, _ in sweep.PASSES)]
for b in [x[0] for x in BANDS] + ['none']:
    out.append('%-8s' % b + ''.join('%22s' % ('%d/%d %.2f%%' % (tab[(p, b)]['p'], tab[(p, b)]['n'], 100 * tab[(p, b)]['p'] / max(tab[(p, b)]['n'], 1))) for p, _ in sweep.PASSES))
open(os.path.join(HERE, 'REPORT.txt'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
