#!/usr/bin/env python3
"""bmm sweep: one setting of the block-macro halting search over every machine no earlier whole-list sweep had decided.

  python3 sweep.py init            freeze the input list (shuffled, fixed seed) in results/input.tsv.gz
  python3 sweep.py run [--workers 2] [--run DIR]     resumable; finished chunks are skipped
  python3 sweep.py status [--run DIR]
  python3 sweep.py collect [--run DIR]               write results/chunks.tsv.gz and results/hits.tsv
"""
import os, sys, gzip, random, subprocess, time, argparse
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SETTING = dict(b=24, phase=12, maxmacro=17000000)
CHUNK = 2000; SEED = 20261211
INPUT = os.path.join(HERE, 'results', 'input.tsv.gz'); BIN = os.path.join(HERE, 'bin', 'bmm')
# decided before this sweep only by single-machine work on the old 500000-500500 list, never by a whole-list sweep
SINGLE_MACHINE = [299156, 299163, 299166, 299234, 299241, 299245, 299307, 299316, 299319, 299356]

def read_list():
    with gzip.open(os.path.join(ROOT, 'data', 'holdouts_389503.txt.gz'), 'rt') as f:
        return [l.split()[0] for l in f.read().split('\n') if l.strip()]

def init():
    if os.path.exists(INPUT): sys.exit('input already frozen: ' + INPUT)
    full = read_list()
    with gzip.open(os.path.join(ROOT, 'data', 'undecided_current.txt.gz'), 'rt') as f:
        ids = [int(l.split()[0]) for l in f if l[:1].isdigit()]
    ids = sorted(set(ids) | set(SINGLE_MACHINE))
    random.Random(SEED).shuffle(ids)
    with gzip.GzipFile(INPUT, 'wb', mtime=0) as g:
        g.write(''.join('%d\t%s\n' % (i, full[i - 1]) for i in ids).encode())
    print(len(ids), 'machines frozen')

def chunks():
    with gzip.open(INPUT, 'rt') as f: L = f.readlines()
    return [L[i:i + CHUNK] for i in range(0, len(L), CHUNK)]

def run(rundir, workers):
    os.makedirs(rundir, exist_ok=True); C = chunks()
    todo = [k for k in range(len(C)) if not os.path.exists(os.path.join(rundir, 'out_%04d.tsv' % k))]
    print('%d/%d chunks to do' % (len(todo), len(C)), flush=True)
    def work(k):
        t = time.time(); out = os.path.join(rundir, 'out_%04d.tsv' % k)
        p = subprocess.run([BIN, 'batch', str(SETTING['b']), str(SETTING['phase']), str(SETTING['maxmacro'])],
                           input=''.join(C[k]), capture_output=True, text=True)
        if p.returncode != 0 or p.stdout.count('\n') != len(C[k]):
            print('FAILED chunk', k, p.returncode, p.stderr[:200], flush=True); return
        with open(out + '.tmp', 'w') as f: f.write(p.stdout)
        os.rename(out + '.tmp', out)
        with open(os.path.join(rundir, 'journal.log'), 'a') as f:
            f.write('%s DONE %04d %.1f\n' % (time.strftime('%Y-%m-%d %H:%M:%S'), k, time.time() - t))
    with ThreadPoolExecutor(workers) as ex: list(ex.map(work, todo))

def rows(rundir):
    for k, c in enumerate(chunks()):
        p = os.path.join(rundir, 'out_%04d.tsv' % k)
        if os.path.exists(p):
            with open(p) as f:
                for l in f: yield l.rstrip('\n').split('\t')

def status(rundir):
    n = len(chunks()); R = list(rows(rundir)); j = os.path.join(rundir, 'journal.log')
    secs = sum(float(l.split()[-1]) for l in open(j)) if os.path.exists(j) else 0
    hits = [r for r in R if r[1] == '1']
    print('machines %d, chunks %d/%d, core-seconds %.0f, halts %d' % (len(R), len(R) // CHUNK + (len(R) % CHUNK > 0), n, secs, len(hits)))
    got = {int(r[0]) for r in hits}
    print('single-machine targets halted:', sorted(got & set(SINGLE_MACHINE)))
    nh = {k: sum(1 for r in R if r[1] == k) for k in '567'}
    print('certified non-halting (bmm statuses 5 run-away, 6 in-place cycle, 7 translated cycle):', nh, '(certificates: python3 tools/cycler_check.py --results)')

def collect(rundir):
    R = list(rows(rundir)); total = sum(len(c) for c in chunks())
    assert len(R) == total, 'incomplete: %d of %d' % (len(R), total)
    R.sort(key=lambda r: int(r[0]))
    full = read_list()
    with gzip.GzipFile(os.path.join(HERE, 'results', 'chunks.tsv.gz'), 'wb', mtime=0) as g:
        g.write(('machine_id\tstatus\tsteps\tlog10_steps\tmacro_steps\tblocks\tcert\n' + ''.join('\t'.join(r + ['-'] * (7 - len(r))) + '\n' for r in R)).encode())
    hits = sorted((r for r in R if r[1] == '1'), key=lambda r: int(r[2]))
    with open(os.path.join(HERE, 'results', 'hits.tsv'), 'w') as f:
        f.write('machine_id\tmachine_code\tsteps\tmacro_steps\n')
        for r in hits: f.write('%s\t%s\t%s\t%s\n' % (r[0], full[int(r[0]) - 1], r[2], r[4]))
    print(len(R), 'rows,', len(hits), 'halts')

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['init', 'run', 'status', 'collect'])
    ap.add_argument('--run', default=os.path.join(HERE, 'run')); ap.add_argument('--workers', type=int, default=2)
    a = ap.parse_args()
    if a.cmd == 'init': init()
    elif a.cmd == 'run': run(a.run, a.workers)
    elif a.cmd == 'status': status(a.run)
    else: collect(a.run)
