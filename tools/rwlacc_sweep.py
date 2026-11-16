#!/usr/bin/env python3
"""Stage 2r sweep: busycoq RWLAcc port over the undecided list machines.

usage: python3 tools/rwlacc_sweep.py --out list/rwlacc_sweep_2r.tsv --bsz 1,2,3,4,5,6,8 --secs 3 [--budget 500] [--jobs 2] [--ids a,b,c]

Resumable: (id, bsz, bmaxT, secs) pairs already in the output file are skipped; `--budget` stops launching new pairs after that
many seconds (background jobs die when a session turn ends, so run it in slices).  Undecided = no record, or a record that is
neither Proved nor Halts.
"""
import argparse, glob, json, os, sys, time, resource
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'deciders'))
import tm, rwlacc

COLS = ['id', 'bsz', 'bmaxT', 'secs', 'result', 'iters', 'time', 'info']


def undecided_ids():
    st = {}
    for p in glob.glob(os.path.join(tm.ROOT, 'machines', '5*', 'result.json')):
        d = json.load(open(p)); st[int(d['id'])] = d.get('status')
    n = len(tm.read_list())
    return [tm.LIST_BASE_ID + k for k in range(n) if st.get(tm.LIST_BASE_ID + k) not in ('Proved', 'Halts')]


def work(a):
    mid, bsz, bmaxT, secs, T, deadline = a
    if time.time() > deadline:
        return None
    resource.setrlimit(resource.RLIMIT_AS, (3 << 30, 3 << 30))
    t0 = time.time()
    try:
        r = rwlacc.decide(tm.from_list(mid), bsz=bsz, bmaxT=bmaxT, T=T, secs=secs)
    except MemoryError:
        r = {'result': 'MEMORY', 'iters': None}
    except Exception as e:                       # keep the sweep going, record the error
        r = {'result': 'ERROR', 'reason': type(e).__name__ + ': ' + str(e)[:80]}
    info = r.get('reason') or ''
    if r.get('result') == 'CLAIMED_NONHALT':
        info = 'loop_validation=%s loop_macro=%s c3=%s' % (r.get('loop_validation'), r.get('loop_len_macro'), r.get('c3', '')[:200])
    return [mid, bsz, bmaxT, secs, r['result'], r.get('iters'), round(time.time() - t0, 2), info.replace('\t', ' ').replace('\n', ' ')]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--bsz', default='1,2,3,4,5,6,8')
    ap.add_argument('--secs', type=float, default=3.0); ap.add_argument('--bmaxT', type=int, default=3200)
    ap.add_argument('--T', type=int, default=10 ** 7); ap.add_argument('--jobs', type=int, default=2)
    ap.add_argument('--budget', type=float, default=500.0); ap.add_argument('--ids', default='')
    a = ap.parse_args()
    ids = [int(x) for x in a.ids.split(',')] if a.ids else undecided_ids()
    done = set()
    if os.path.exists(a.out):
        for line in open(a.out).read().split('\n')[1:]:
            f = line.split('\t')
            if len(f) >= 4: done.add((int(f[0]), int(f[1]), int(f[2]), float(f[3])))
    else:
        open(a.out, 'w').write('\t'.join(COLS) + '\n')
    deadline = time.time() + a.budget
    tasks = [(m, int(b), a.bmaxT, a.secs, a.T, deadline) for b in a.bsz.split(',') for m in ids if (m, int(b), a.bmaxT, a.secs) not in done]
    print('ids %d, pending tasks %d' % (len(ids), len(tasks)), flush=True)
    t0 = time.time(); n = 0; hits = []
    with Pool(a.jobs) as pool, open(a.out, 'a') as f:
        it = pool.imap_unordered(work, tasks, chunksize=1)
        for row in it:
            if row is None: continue
            f.write('\t'.join(str(x) for x in row) + '\n'); f.flush(); n += 1
            if row[4] in ('CLAIMED_NONHALT', 'HALT_REACHABLE'):
                hits.append(row); print('HIT', row[:7], flush=True)
    print('done %d tasks in %.0f s; hits %d' % (n, time.time() - t0, len(hits)))


if __name__ == '__main__':
    main()
