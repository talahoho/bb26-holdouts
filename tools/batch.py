#!/usr/bin/env python3
"""Batch stage 1 over the whole slice list without creating machine folders.

usage: batch.py [--budget 1e8] [--jobs 2] [--out list/slice_profile.tsv] [--first N]
Writes one row per list machine.  Raw files go to .cache/batch/.  The table is a first-cut triage only.
"""
import os, sys, json, argparse
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tm, profile


def one(args):
    mid, s, budget = args
    d = os.path.join(tm.ROOT, '.cache', 'batch', str(mid))
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'm.txt'), 'w').write(s + '\n')
    try:
        o = profile.run(mid, budget, mdir=d)
    except SystemExit as e:
        return {'id': mid, 'error': str(e)}
    g = o['growth']
    def law(side):
        qp = o['laws'][side].get('quasi_poly') or {}
        rc = o['laws'][side].get('recurrence') or {}
        if qp.get('found'): return 'poly(d%d,p%d)' % (qp['degree'], qp['period'])
        if rc.get('found'): return 'rec(%d%s)' % (rc['order'], 'w' if rc['weak'] else '')
        return '-'
    return {'id': mid, 'verdict': 'HALT %d' % o['halt']['steps'] if o['result']['halted'] else 'no-halt',
            'agree': o['simulators_agree'], 'cls': g.get('class'), 'exp': g.get('width_exponent_last5'),
            'width': g.get('width_last'), 'lfrozen': g.get('left_frozen'), 'rfrozen': g.get('right_frozen'),
            'nL': o['result']['nL'], 'nR': o['result']['nR'], 'lawL': law('left'), 'lawR': law('right'),
            'rare': ','.join(r['cell'] for r in o['usage']['rare']), 'secs': o['secs_total']}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--budget', type=float, default=1e8)
    ap.add_argument('--jobs', type=int, default=2)
    ap.add_argument('--out')
    ap.add_argument('--first', type=int, default=0)
    a = ap.parse_args()
    L = tm.read_list()
    items = [(tm.LIST_BASE_ID + i, s, a.budget) for i, s in enumerate(L)]
    if a.first: items = items[:a.first]
    with Pool(a.jobs) as p:
        rows = p.map(one, items, chunksize=4)
    cols = ['id', 'verdict', 'agree', 'cls', 'exp', 'width', 'lfrozen', 'rfrozen', 'nL', 'nR', 'lawL', 'lawR', 'rare', 'secs']
    lines = ['\t'.join(cols)]
    for r in rows:
        lines.append('\t'.join(str(r.get(c, '')) for c in cols) if 'error' not in r else '%d\\tERROR %s' % (r['id'], r['error']))
    txt = '\n'.join(lines) + '\n'
    if a.out:
        open(a.out, 'w').write(txt)
    bad = [r['id'] for r in rows if 'error' in r or not r.get('agree', True)]
    print('%d machines, %d with errors or simulator disagreement: %s' % (len(rows), len(bad), bad[:20]))
    return rows


if __name__ == '__main__':
    main()
