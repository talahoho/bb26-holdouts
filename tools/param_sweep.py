#!/usr/bin/env python3
"""Stage 2t sweep: untried parameter grids of existing deciders over the undecided list machines.

usage: python3 tools/param_sweep.py --grid bcps_h3 --out list/param_sweep_2t.tsv [--budget 500] [--jobs 2] [--ids a,b] [--rungs 0,3]

Rows: id, grid, rung, params, result, secs.  Resumable: (id, grid, rung) pairs already in --out are skipped; --budget stops launching new pairs after that
many seconds.  A PROVED_NONHALT row was accepted by the decider's independent checker (plugins.py); record it afterwards with tools/decide.py --tier <grid>.
Machine loop order: rung-major (all machines for rung 0, then rung 1 ...), so a budget cut leaves whole rungs done.
"""
import argparse, os, sys, time
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'deciders'))
import tm, decide
from rwlacc_sweep import undecided_ids

def work(a):
    mid, grid, k, deadline = a
    if time.time() > deadline: return None
    name, kw = decide.TIERS[grid][k]
    t0 = time.time()
    try:
        d = decide.attempt(tm.from_list(mid), name, kw); d.pop('cert', None)
        res = d['result']
        if res == 'CERTIFICATE_REJECTED': res += ':' + str(d.get('check', {}).get('msg'))[:60]
    except Exception as e:
        res = 'ERROR:' + type(e).__name__ + str(e)[:60]
    ps = ' '.join('%s=%s' % kv for kv in kw.items() if kv[0] not in ('secs',))
    return [mid, grid, k, name + ' ' + ps, res, round(time.time() - t0, 2)]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--grid', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--budget', type=float, default=500); ap.add_argument('--jobs', type=int, default=2)
    ap.add_argument('--ids', default=''); ap.add_argument('--rungs', default='')
    a = ap.parse_args()
    done = set()
    if os.path.exists(a.out):
        for l in open(a.out):
            f = l.rstrip('\n').split('\t')
            if f[0].isdigit(): done.add((int(f[0]), f[1], int(f[2])))
    ids = [int(x) for x in a.ids.split(',')] if a.ids else undecided_ids()
    ks = [int(x) for x in a.rungs.split(',')] if a.rungs else range(len(decide.TIERS[a.grid]))
    dl = time.time() + a.budget
    items = [(m, a.grid, k, dl) for k in ks for m in ids if (m, a.grid, k) not in done]
    new = not os.path.exists(a.out)
    with open(a.out, 'a') as f, Pool(a.jobs) as p:
        if new: f.write('id\tgrid\trung\tparams\tresult\tsecs\n')
        n = 0
        for r in p.imap(work, items, chunksize=1):
            if r is None: continue
            f.write('\t'.join(map(str, r)) + '\n'); f.flush(); n += 1
            if r[4].startswith('PROVED') or r[4].startswith('CERT'): print('!!', r, flush=True)
    print('ran', n, 'of', len(items), 'pending pairs')
if __name__ == '__main__': main()
