#!/usr/bin/env python3
"""Resumable FAR sweep (farx, the binary built by ../farx_sweep/build.sh), ONE setting over EVERY still-undecided machine (whole list),
with the mirrored search, other seeds and d = 8 that the first farx sweep did not use.
  python3 sweep.py run --setting f8m [--workers 2] [--max-hours H]     run / resume (finished chunks are never repeated)
  python3 sweep.py status --setting f8m  Every certificate is re-checked by
tools/deciders/far_check.py (shares no code with the search) before it is saved; only accepted proofs count.
State: results/<pass>/c<chunk>.json (summary) and c<chunk>.certs.jsonl.gz (accepted certificates).
"""
import os, sys, json, gzip, time, random, argparse, subprocess, glob
from concurrent.futures import ThreadPoolExecutor, FIRST_COMPLETED, wait
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(REPO, 'tools'), os.path.join(REPO, 'tools', 'deciders')]
import far_check
STATUS = os.path.join(REPO, 'sweeps', 'data', 'machine_status_389503.tsv.gz')
RES = os.path.join(HERE, 'results'); BIN = os.environ.get('FARX', os.path.join(HERE, '..', 'farx_sweep', 'bin', 'farx'))
CHUNK = 500; SEED = 20261208
COMMON = ['conf=10000', 'a0=1', 'sym=0', 'k.stable=2', 'k.simplify=0']
# One sweep = one setting over every machine that is still undecided (whole list).  Chosen from whole-list pilots (600 random machines):
# d8 mirrored seed 2: 2 proofs, d6/d7 mirrored: 1 each, at 0.36-0.5 s per machine.
SETTINGS = {'f8m': ['d=8', 'mirror=1', 'seed=2'] + COMMON, 'f7m': ['d=7', 'mirror=1', 'seed=3', 'conf=20000'] + COMMON[1:]}
SETTING = 'f8m'
PASSES = [(SETTING, SETTINGS[SETTING])]


def machines():
    """Every machine in data/undecided_current.txt.gz that no earlier sweep of this series proved (ruleset_sweep/results/*/*.jsonl),
    in a fixed shuffled order."""
    frozen = os.path.join(HERE, 'results', SETTING, 'input.tsv.gz')      # the input list is frozen when the sweep starts, so restarts never shift chunks
    if os.path.exists(frozen):
        with gzip.open(frozen, 'rt') as f:
            return [(int(l.split()[0]), l.split()[1]) for l in f]
    proved = set()
    for fn in glob.glob(os.path.join(REPO, 'sweeps', 'ruleset_sweep', 'results', '*', 'c*.jsonl')):
        with open(fn) as f:
            for l in f:
                if '"cert"' in l: proved.add(json.loads(l)['id'])
    for fn in glob.glob(os.path.join(HERE, 'results', '*', 'c*.certs.jsonl.gz')):
        if '/%s/' % SETTING in fn: continue
        with gzip.open(fn, 'rt') as f:
            proved |= {json.loads(l)['id'] for l in f if l.strip()}
    rows = []
    with gzip.open(os.path.join(REPO, 'sweeps', 'data', 'undecided_current.txt.gz'), 'rt') as f:
        for l in f:
            i, code = l.split()
            if int(i) not in proved: rows.append((int(i), code))
    random.Random(SEED).shuffle(rows)
    os.makedirs(os.path.dirname(frozen), exist_ok=True)
    with gzip.open(frozen, 'wt') as f:
        f.write(''.join('%d\t%s\n' % r for r in rows))
    return rows


def path(p, k, ext='json'):
    return os.path.join(RES, p, 'c%04d.%s' % (k, ext))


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
    total = (len(machines()) + CHUNK - 1) // CHUNK; tp = 0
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
    a.add_argument('--setting', default='f8m'); a.add_argument('--workers', type=int, default=2); a.add_argument('--max-hours', type=float, default=0)
    o = a.parse_args(); SETTING = o.setting; PASSES = [(SETTING, SETTINGS[SETTING])]
    run(o.workers, o.max_hours) if o.cmd == 'run' else status()
