#!/usr/bin/env python3
"""Aggregate the rule-set sweep (complete or partial): re-verify every certificate with ruleset_check, publish the proof list and certificates.
  python3 report.py [--pass rs1]
Writes ../../data/nonhalting_proved_ruleset.tsv (machine_id, machine_code, stage, checker), results/<pass>/certs.jsonl.gz, results/<pass>/outcomes.tsv.gz
(one row per machine: id, result, seconds, candidates tried) and REPORT.txt.  Only proofs made by this sweep are counted."""
import os, sys, json, gzip, glob, collections, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(REPO, 'tools'), os.path.join(REPO, 'tools', 'deciders')]
import ruleset_check as rc
a = argparse.ArgumentParser(); a.add_argument('--pass', dest='p', default='rs1'); o = a.parse_args()
cls = {}
with gzip.open(os.path.join(REPO, 'data', 'growth_class_389503.tsv.gz'), 'rt') as f:
    next(f)
    for l in f:
        i, c = l.split(); cls[int(i)] = c
cnt = collections.Counter(); cpu = collections.Counter(); proved = []; bad = 0; res = collections.Counter(); caps = collections.Counter()
rows = []
if not glob.glob(os.path.join(HERE, 'results', o.p, 'c*.jsonl')):
    sys.exit('no per-chunk files in results/%s (they are not committed): nothing to aggregate, lists left unchanged' % o.p)
for fn in sorted(glob.glob(os.path.join(HERE, 'results', o.p, 'c*.jsonl'))):
    for l in open(fn):
        r = json.loads(l); c = cls.get(r['id'], '?'); cnt[c] += 1; cpu[c] += r['s']; res[r['r']] += 1
        rows.append((r['id'], r['r'], r['s'], r.get('tried', 0)))
        if 'cert' in r:
            ok, msg, _ = rc.check(r['code'], r['cert'])
            if ok: proved.append(r); cnt[c, 'p'] += 1
            else: bad += 1
with gzip.open(os.path.join(HERE, 'results', o.p, 'certs.jsonl.gz'), 'wt') as f:
    for r in proved: f.write(json.dumps({'id': r['id'], 'code': r['code'], 'cert': r['cert']}, separators=(',', ':')) + '\n')
with gzip.open(os.path.join(HERE, 'results', o.p, 'outcomes.tsv.gz'), 'wt') as f:
    f.write('id\tresult\tsecs\ttried\n'); f.write(''.join('%d\t%s\t%s\t%d\n' % r for r in rows))
with open(os.path.join(REPO, 'data', 'nonhalting_proved_ruleset.tsv'), 'w') as f:
    f.write('machine_id\tmachine_code\tstage\tchecker\n')
    for r in sorted(proved, key=lambda r: r['id']): f.write('%d\t%s\truleset-%s\tOK\n' % (r['id'], r['code'], o.p))
L = ['rule-set sweep %s: %d machines run, %d proved (%.3f%%), %d rejected on re-check, %.1f core-h' % (o.p, len(rows), len(proved), 100 * len(proved) / max(len(rows), 1), bad, sum(cpu.values()) / 3600),
     'outcomes: ' + ', '.join('%s %d' % kv for kv in res.most_common())]
for c in ('sqrt', 'cbrt', 'log'):
    L.append('growth class %-4s: %6d run, %5d proved (%.2f%%), %.1f core-h, %.2f s/machine' % (c, cnt[c], cnt[c, 'p'], 100 * cnt[c, 'p'] / max(cnt[c], 1), cpu[c] / 3600, cpu[c] / max(cnt[c], 1)))
open(os.path.join(HERE, 'REPORT.txt'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
