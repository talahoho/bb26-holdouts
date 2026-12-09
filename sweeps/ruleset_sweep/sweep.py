#!/usr/bin/env python3
"""Resumable rule-set induction sweep (tools/deciders/ruleset.py) over ALL undecided machines (one parameter setting, whole list).
  python3 sweep.py run [--classes all|cbrt,sqrt,log: optional filter, default all] [--secs 1.0 per-machine cap] [--workers 2] [--max-hours H] [--chunk 200] [--pass rs1]
  python3 sweep.py status [--pass rs1]
Machines are grouped by tape-growth class (data/growth_class_389503.tsv.gz: 'cbrt' = width ~ t^(1/3), 'sqrt' = ~ t^(1/2), 'log').
Every certificate is accepted by tools/deciders/ruleset_check.py inside ruleset.decide and is re-checked here from scratch.
State: results/<pass>/c<chunk>.jsonl (one line per machine: id, result, secs, tried, [certificate]).  Finished chunks are never repeated.
"""
import os, sys, json, gzip, time, random, argparse
import multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(REPO, 'tools'), os.path.join(REPO, 'tools', 'deciders')]
DATA = os.path.join(REPO, 'sweeps', 'data')
SEED = 20261208


def load(classes):
    if 'all' in classes:                         # whole list: every undecided machine, fixed shuffled order
        rows = []
        with gzip.open(os.path.join(DATA, 'undecided_current.txt.gz'), 'rt') as f:
            for l in f:
                i, code = l.split(); rows.append((int(i), code))
        random.Random(SEED).shuffle(rows)
        return rows
    cls = {}
    with gzip.open(os.path.join(DATA, 'growth_class_389503.tsv.gz'), 'rt') as f:
        next(f)
        for l in f:
            i, c = l.split(); cls[int(i)] = c
    rows = []
    with gzip.open(os.path.join(DATA, 'undecided_current.txt.gz'), 'rt') as f:
        for l in f:
            i, code = l.split()
            if cls.get(int(i)) in classes: rows.append((int(i), code))
    random.Random(SEED).shuffle(rows)          # fixed order: chunk k is always the same machines
    return rows


def path(p, k):
    return os.path.join(HERE, 'results', p, 'c%05d.jsonl' % k)


def work(a):
    p, k, chunk, budget, secs = a
    import ruleset, ruleset_check as rc
    out = []
    for i, code in chunk:
        t = time.time()
        try:
            r = ruleset.decide(code, budget=budget, secs=secs)
            row = {'id': i, 'r': r['result'], 's': round(time.time() - t, 2), 'tried': r.get('tried', 0)}
            if r['result'] == 'PROVED_NONHALT':
                ok, msg, _ = rc.check(code, r['cert'])
                if ok: row['cert'] = r['cert']; row['code'] = code
                else: row['r'] = 'REJECTED'; row['msg'] = msg[:80]
        except Exception as e:
            row = {'id': i, 'r': 'ERROR', 's': round(time.time() - t, 2), 'msg': str(e)[:80]}
        out.append(row)
    tmp = path(p, k) + '.tmp'
    os.makedirs(os.path.dirname(tmp), exist_ok=True)
    with open(tmp, 'w') as f:
        for r in out: f.write(json.dumps(r, separators=(',', ':')) + '\n')
    os.replace(tmp, path(p, k))
    return k, sum(1 for r in out if 'cert' in r), len(out), round(sum(r['s'] for r in out), 1)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('--classes', default='all'); ap.add_argument('--workers', type=int, default=2)
    ap.add_argument('--max-hours', type=float, default=1e9); ap.add_argument('--chunk', type=int, default=200); ap.add_argument('--pass', dest='p', default='rs1')
    ap.add_argument('--budget', type=int, default=300000); ap.add_argument('--secs', type=float, default=1.0)
    a = ap.parse_args()
    rows = load(set(a.classes.split(',')))
    chunks = [rows[i:i + a.chunk] for i in range(0, len(rows), a.chunk)]
    todo = [(a.p, k, c, a.budget, a.secs) for k, c in enumerate(chunks) if not os.path.exists(path(a.p, k))]
    print('machines %d chunks %d todo %d' % (len(rows), len(chunks), len(todo)), flush=True)
    if a.cmd == 'status':
        proved = ran = 0; cpu = 0.0
        for k in range(len(chunks)):
            if os.path.exists(path(a.p, k)):
                for l in open(path(a.p, k)):
                    r = json.loads(l); ran += 1; cpu += r['s']; proved += 'cert' in r
        print('ran %d proved %d (%.2f%%) cpu %.2f h' % (ran, proved, 100 * proved / max(ran, 1), cpu / 3600)); return
    t0 = time.time()
    with mp.Pool(a.workers, maxtasksperchild=20) as P:
        for k, pr, n, cpu in P.imap_unordered(work, todo):
            print('chunk %d: %d proved / %d, cpu %.0fs, elapsed %.2f h' % (k, pr, n, cpu, (time.time() - t0) / 3600), flush=True)
            if time.time() - t0 > a.max_hours * 3600: P.terminate(); break


if __name__ == '__main__':
    main()
