#!/usr/bin/env python3
"""bmmc sweep: one setting of the block-macro engine with excursion memo over every undecided machine (data/undecided_current.txt.gz).

  python3 sweep.py init                         freeze the input list (shuffled, fixed seed) in results/input.tsv.gz
  python3 sweep.py run [--workers 2] [--run DIR]  resumable; finished chunks are skipped
  python3 sweep.py status [--run DIR]
  python3 sweep.py collect [--run DIR]          write results/chunks.tsv.gz, results/hits.tsv, results/cycles.tsv
Setting (all work budgets, so reruns are identical): block 8, head phase 0, 4e8 macro steps; plain steps for the first 2^20 macro steps,
then abandon (status 8) if the largest run count is below 5000; after that the excursion memo (window 3 runs per stack, at most 2048
macro steps per excursion).  Status: 1 halt, 0 budget, 2 block table full, 3 run stack full, 4 >2e6 steps in one block, 5/6/7 certified
non-halting (run-away / in-place / translated cycle), 8 pruned.
"""
import os, sys, gzip, random, subprocess, time, argparse
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
SETTING = dict(b=8, phase=0, maxmacro=400000000)
ENV = dict(BMC_W='3', BMC_EMAX='2048', BMC_FROM='1048576', BMC_PRUNE_AT='1048576', BMC_PRUNE_CNT='5000')
CHUNK = 2000; SEED = 20261222
INPUT = os.path.join(HERE, 'results', 'input.tsv.gz'); BIN = os.path.join(HERE, 'bin', 'bmmc')

def read_list():
    with gzip.open(os.path.join(ROOT, 'data', 'holdouts_389503.txt.gz'), 'rt') as f:
        return [l.split()[0] for l in f.read().split('\n') if l.strip()]

def init():
    if os.path.exists(INPUT): sys.exit('input already frozen: ' + INPUT)
    full = read_list()
    with gzip.open(os.path.join(ROOT, 'data', 'undecided_current.txt.gz'), 'rt') as f:
        ids = sorted({int(l.split()[0]) for l in f if l[:1].isdigit()})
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
    env = dict(os.environ, **ENV)
    def work(k):
        t = time.time(); out = os.path.join(rundir, 'out_%04d.tsv' % k)
        p = subprocess.run([BIN, 'batch', str(SETTING['b']), str(SETTING['phase']), str(SETTING['maxmacro'])],
                           input=''.join(C[k]), capture_output=True, text=True, env=env)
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
    cnt = {}
    for r in R: cnt[r[1]] = cnt.get(r[1], 0) + 1
    print('machines %d, chunks done %d/%d, core-seconds %.0f, by status %s' % (len(R), len(list(os.path.join(rundir, f) for f in os.listdir(rundir) if f.startswith('out_') and f.endswith('.tsv'))), n, secs, dict(sorted(cnt.items()))))
    got = {int(r[0]) for r in R if r[1] == '1'}
    print('299234 halted:', 299234 in got)

def collect(rundir):
    R = list(rows(rundir)); total = sum(len(c) for c in chunks())
    assert len(R) == total, 'incomplete: %d of %d' % (len(R), total)
    R.sort(key=lambda r: int(r[0])); full = read_list()
    with gzip.GzipFile(os.path.join(HERE, 'results', 'chunks.tsv.gz'), 'wb', mtime=0) as g:
        g.write(('machine_id\tstatus\tsteps\tlog10_steps\tmacro_steps\tblocks\tcert\n' + ''.join('\t'.join(r + ['-'] * (7 - len(r))) + '\n' for r in R)).encode())
    hits = sorted((r for r in R if r[1] == '1'), key=lambda r: int(r[2]))
    with open(os.path.join(HERE, 'results', 'hits.tsv'), 'w') as f:
        f.write('machine_id\tmachine_code\tsteps\tmacro_steps\n')
        for r in hits: f.write('%s\t%s\t%s\t%s\n' % (r[0], full[int(r[0]) - 1], r[2], r[4]))
    cyc = [r for r in R if r[1] in ('5', '6', '7')]
    with open(os.path.join(HERE, 'results', 'cycles.tsv'), 'w') as f:
        f.write('machine_id\tmachine_code\tstatus\tcert\n')
        for r in cyc: f.write('%s\t%s\t%s\t%s\n' % (r[0], full[int(r[0]) - 1], r[1], r[6] if len(r) > 6 else '-'))
    print(len(hits), 'halters,', len(cyc), 'certified non-halting claims')

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('--workers', type=int, default=2)
    ap.add_argument('--run', default=os.path.join(HERE, 'run'))
    a = ap.parse_args()
    {'init': lambda: init(), 'run': lambda: run(a.run, a.workers), 'status': lambda: status(a.run), 'collect': lambda: collect(a.run)}[a.cmd]()
