#!/usr/bin/env python3
"""Resumable two-pass FAR sweep (farx: single-initial-state NFA FAR, Kissat) over the 378,909 undecided machines.
  python3 sweep.py run [--workers 2] [--max-hours H]     run / resume (finished chunks are never repeated)
  python3 sweep.py status                                progress, proofs, ETA
Pass d6 runs on every machine; pass d7 runs on the d6 survivors.  Every certificate is re-checked by
tools/deciders/far_check.py (shares no code with the search) before it is saved; only accepted proofs count.
State: results/<pass>/c<chunk>.json (summary) and c<chunk>.certs.jsonl.gz (accepted certificates).
"""
import os, sys, json, gzip, time, random, argparse, subprocess, glob
from concurrent.futures import ThreadPoolExecutor, FIRST_COMPLETED, wait
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(REPO, 'tools'), os.path.join(REPO, 'tools', 'deciders')]
import far_check
STATUS = os.path.join(REPO, 'data', 'machine_status_389503.tsv.gz')
RES = os.path.join(HERE, 'results'); BIN = os.environ.get('FARX', os.path.join(HERE, 'bin', 'farx'))
CHUNK = 500; SEED = 20261204
COMMON = ['conf=10000', 'a0=1', 'sym=0', 'k.stable=2', 'k.simplify=0']
PASSES = [('d6', ['d=6'] + COMMON), ('d7', ['d=7'] + COMMON)]


def machines():
    """The sweep input: every UNDECIDED machine of the status table as it stood before this sweep.
    Order: highest-yield reach bands first (1e10-1e14, then 1e9-1e10, then the rest), shuffled within a band."""
    rows = []
    with gzip.open(os.path.join(HERE, 'input_status.tsv.gz') if os.path.exists(os.path.join(HERE, 'input_status.tsv.gz')) else STATUS, 'rt') as f:
        next(f)
        for l in f:
            p = l.rstrip('\n').split('\t')
            if p[2] == 'UNDECIDED':
                r = float(p[4]) if p[4] else -1.0
                band = 0 if 10 <= r < 14 else 1 if 9 <= r < 10 else 2
                rows.append((band, int(p[0]), p[1]))
    assert len(rows) == 378909, len(rows)
    rows.sort(key=lambda x: x[1]); random.Random(SEED).shuffle(rows); rows.sort(key=lambda x: x[0])
    return [(i, c) for _, i, c in rows]


def path(p, k, ext='json'):
    return os.path.join(RES, p, 'c%04d.%s' % (k, ext))


def unpack():
    """The finished sweep is committed as results/<pass>/{chunks,certs}.jsonl.gz; expand into per-chunk files (git-ignored)
    so that status, resume and report.py can use them.  Existing chunk files are left alone."""
    for p, _ in PASSES:
        f = os.path.join(RES, p, 'chunks.jsonl.gz')
        if not os.path.exists(f):
            continue
        certs = {}
        with gzip.open(os.path.join(RES, p, 'certs.jsonl.gz'), 'rt') as g:
            for l in g:
                r = json.loads(l); certs.setdefault(r.pop('chunk'), []).append(json.dumps(r, separators=(',', ':')) + '\n')
        with gzip.open(f, 'rt') as g:
            for l in g:
                k = json.loads(l)['chunk']
                if not os.path.exists(path(p, k)):
                    with gzip.open(path(p, k, 'certs.jsonl.gz'), 'wt') as o:
                        o.write(''.join(certs.get(k, [])))
                    with open(path(p, k), 'w') as o:
                        o.write(l.strip())


def certs_of(p, k):
    with gzip.open(path(p, k, 'certs.jsonl.gz'), 'rt') as f:
        return [json.loads(l) for l in f if l.strip()]


def job(pi, k, chunk):
    p, args = PASSES[pi]
    done = set()
    for q, _ in PASSES[:pi]:
        done |= {r['id'] for r in certs_of(q, k)}
    todo = [(i, c) for i, c in chunk if i not in done]
    tmp = path(p, k, 'raw')
    t0 = time.time()
    out = subprocess.run([BIN] + args + ['certs=' + tmp], input=''.join('%d %s\n' % x for x in todo),
                         capture_output=True, text=True, check=True).stdout
    rows = [l.split('\t') for l in out.splitlines()]
    assert len(rows) == len(todo), 'short output'
    codes = dict(todo); good = []; rejected = []
    with open(tmp) as f:
        for l in f:
            r = json.loads(l)
            if codes[r['id']] == r['code'] and far_check.check(r['code'], r['cert'])[0]:
                good.append(r)
            else:
                rejected.append(r['id'])
    os.remove(tmp)
    cp = path(p, k, 'certs.jsonl.gz')
    with gzip.open(cp + '.tmp', 'wt') as f:
        f.write(''.join(json.dumps(r, separators=(',', ':')) + '\n' for r in good))
    os.rename(cp + '.tmp', cp)
    s = dict(chunk=k, n=len(todo), proved=len(good), rejected=rejected,
             no_automaton=[int(r[0]) for r in rows if r[2] == 'NO_AUTOMATON'],
             limit=sum(r[2] == 'LIMIT' for r in rows), cpu=round(sum(float(r[3]) for r in rows), 1),
             wall=round(time.time() - t0, 1), args=args, finished=int(time.time()))
    with open(path(p, k) + '.tmp', 'w') as f:
        json.dump(s, f, separators=(',', ':'))
    os.rename(path(p, k) + '.tmp', path(p, k))
    return p, k, s


def run(workers, max_hours):
    unpack()
    M = machines(); chunks = [M[i:i + CHUNK] for i in range(0, len(M), CHUNK)]
    for p, _ in PASSES:
        os.makedirs(os.path.join(RES, p), exist_ok=True)
    todo = [(pi, k) for pi, (p, _) in enumerate(PASSES) for k in range(len(chunks)) if not os.path.exists(path(p, k))]
    print('%d chunk jobs to do' % len(todo), flush=True); t0 = time.time()
    with ThreadPoolExecutor(workers) as ex:
        live = set(); it = iter(todo); more = True
        while True:
            while more and len(live) < workers:
                j = next(it, None)
                if j is None or (max_hours and time.time() - t0 > max_hours * 3600):
                    more = False; break
                live.add(ex.submit(job, j[0], j[1], chunks[j[1]]))
            if not live:
                break
            fin, live = wait(live, return_when=FIRST_COMPLETED)
            for f in fin:
                p, k, s = f.result()
                print(time.strftime('%d %H:%M:%S'), p, k, 'n=%d proved=%d rej=%d cpu=%.0f' % (s['n'], s['proved'], len(s['rejected']), s['cpu']), flush=True)
    status()


def status():
    unpack()
    total = (378909 + CHUNK - 1) // CHUNK; tp = 0
    for p, _ in PASSES:
        S = [json.load(open(f)) for f in glob.glob(os.path.join(RES, p, 'c*.json'))]
        n = sum(s['n'] for s in S); pr = sum(s['proved'] for s in S); cpu = sum(s['cpu'] for s in S); tp += pr
        line = '%s: %d/%d chunks, %d machines, %d proved (%.3f%%), %d rejected, %.1f core-h' % (
            p, len(S), total, n, pr, 100.0 * pr / max(n, 1), sum(len(s['rejected']) for s in S), cpu / 3600)
        if S and len(S) < total:
            line += ', about %.1f h left on 2 cores' % (cpu / len(S) * (total - len(S)) / 2 / 3600)
        print(line)
    print('total accepted proofs:', tp)


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('cmd', choices=['run', 'status'])
    a.add_argument('--workers', type=int, default=2); a.add_argument('--max-hours', type=float, default=0)
    o = a.parse_args()
    run(o.workers, o.max_hours) if o.cmd == 'run' else status()
