#!/usr/bin/env python3
"""Aggregate sweep 2 (farx d8 mirrored): re-verify every certificate with far_check, consolidate, publish the proof list.
  python3 report.py [--setting f8m]
Writes results/<setting>/certs.jsonl.gz, results/<setting>/chunks.tsv (per-chunk counts), ../../data/nonhalting_proved_farx2.tsv, REPORT.txt."""
import os, sys, json, gzip, glob, collections, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(REPO, 'tools'), os.path.join(REPO, 'tools', 'deciders')]
import far_check
a = argparse.ArgumentParser(); a.add_argument('--setting', default='f8m'); o = a.parse_args()
R = os.path.join(HERE, 'results', o.setting)
cls = {}
with gzip.open(os.path.join(REPO, 'data', 'growth_class_389503.tsv.gz'), 'rt') as f:
    next(f)
    for l in f:
        i, c = l.split(); cls[int(i)] = c
inp = collections.Counter()
with gzip.open(os.path.join(R, 'input.tsv.gz'), 'rt') as f:
    for l in f: inp[cls.get(int(l.split()[0]), '?')] += 1
if not glob.glob(os.path.join(R, 'c*.json')):
    sys.exit('no per-chunk files in %s (they are not committed): nothing to aggregate, lists left unchanged' % R)
proved = []; bad = 0; n = cpu = nchunk = lim = noaut = 0; rows = []
for fn in sorted(glob.glob(os.path.join(R, 'c*.json'))):
    s = json.load(open(fn)); nchunk += 1; n += s['n']; cpu += s['cpu']; lim += s['limit']; noaut += len(s['no_automaton'])
    rows.append((s['chunk'], s['n'], s['proved'], s['cpu']))
    with gzip.open(fn.replace('.json', '.certs.jsonl.gz'), 'rt') as f:
        for l in f:
            if not l.strip(): continue
            r = json.loads(l)
            if far_check.check(r['code'], r['cert'])[0]: proved.append(r)
            else: bad += 1
with gzip.open(os.path.join(R, 'certs.jsonl.gz'), 'wt') as f:
    for r in proved: f.write(json.dumps(r, separators=(',', ':')) + '\n')
with open(os.path.join(R, 'chunks.tsv'), 'w') as f:
    f.write('chunk\tmachines\tproved\tcpu_s\n'); f.write(''.join('%d\t%d\t%d\t%.1f\n' % r for r in rows))
with open(os.path.join(REPO, 'data', 'nonhalting_proved_farx2.tsv'), 'w') as f:
    f.write('machine_id\tmachine_code\tstage\tchecker\n')
    for r in sorted(proved, key=lambda r: r['id']): f.write('%d\t%s\tfarx2-%s\tOK\n' % (r['id'], r['code'], o.setting))
pc = collections.Counter(cls.get(r['id'], '?') for r in proved)
L = ['farx2 sweep %s: %d chunks, %d machines run, %d proved (%.3f%%), %d rejected on re-check, %d NO_AUTOMATON, %.1f core-h' % (o.setting, nchunk, n, len(proved), 100 * len(proved) / max(n, 1), bad, noaut, cpu / 3600)]
L.append('yield per core-hour: %.1f proofs' % (len(proved) / max(cpu / 3600, 1e-9)))
for c in ('sqrt', 'cbrt', 'log'):
    L.append('growth class %-4s: %6d in input, %5d proved (%.2f%%)' % (c, inp[c], pc[c], 100 * pc[c] / max(inp[c], 1)))
open(os.path.join(HERE, 'REPORT.txt'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
