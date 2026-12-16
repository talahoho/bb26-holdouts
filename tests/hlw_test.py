"""Tests for sweeps/hlw_sweep/src/hlw.cpp (the batch hashlife of the hlw sweep): halting step counts against the plain simulator
tools/cyc.c, every non-halting certificate accepted by tools/cycler_check.py, no contradiction between the two engines, known long
halters, and results independent of the order in which machines are processed (tables are reused; the memo tag wraps at 511)."""
import os, sys, re, json, gzip, random, shutil, subprocess, tempfile, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import cycler_check

def rand_machine(R):
    cells = ['%d%s%s' % (R.randrange(6), R.choice('LR'), R.choice('AB')) for _ in range(12)]
    cells[R.randrange(1, 12)] = '---'
    return ''.join(cells[:6]) + '_' + ''.join(cells[6:])

def main(check=None):
    fails = []
    def chk(name, cond, detail=''):
        if check: return check(name, cond, detail)
        print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else '  ' + str(detail)))
        if not cond: fails.append(name)
    d = tempfile.mkdtemp()
    cxx = shutil.which('clang++') or 'g++'
    hlw = os.path.join(d, 'hlw'); cyc = os.path.join(d, 'cyc')
    subprocess.run([cxx, '-O2', '-o', hlw, os.path.join(ROOT, 'sweeps', 'hlw_sweep', 'src', 'hlw.cpp')], check=True)
    subprocess.run([shutil.which('gcc') or 'cc', '-O2', '-o', cyc, os.path.join(ROOT, 'tools', 'cyc.c')], check=True)
    def run(codes, *args):
        p = subprocess.run([hlw, 'batch'] + list(args), input=''.join('%d %s\n' % (i, c) for i, c in codes), capture_output=True, text=True, check=True)
        return {int(r[0]): r[1:] for r in (l.split('\t') for l in p.stdout.splitlines())}

    R = random.Random(20261213); codes = list(enumerate(rand_machine(R) for _ in range(3000)))
    small = ['calls=200000', 'memo=18', 'mb=18']
    H = run(codes, *small)
    p = subprocess.run([cyc, 'batch', '100000'], input=''.join('%d %s\n' % c for c in codes), capture_output=True, text=True, check=True)
    P = {}
    for l in p.stdout.splitlines():
        i, rest = l.split('\t'); m = re.search(r'kind=(\w+) steps=(\d+)', rest); P[int(i)] = (m[1], int(m[2]))
    both = [i for i, _ in codes if P[i][0] == 'HALT']
    bad = [i for i in both if not (H[i][0] == '1' and int(H[i][1]) == P[i][1])]
    chk('hlw halts with the plain simulator step count on every halting random machine', len(both) > 300 and not bad, (len(both), bad[:5]))
    bad = [i for i, _ in codes if H[i][0] == '1' and P[i][0] not in ('HALT', 'BUDGET')]
    chk('hlw never halts a machine the plain simulator certifies non-halting', not bad, bad[:5])
    bad = [i for i, _ in codes if H[i][0] == '1' and P[i][0] == 'BUDGET' and int(H[i][1]) <= 100000]
    chk('no early hlw halt that the plain simulator missed', not bad, bad[:5])
    got = collections.Counter(); bad = []
    for i, c in codes:
        if H[i][0] in '567':
            if P[i][0] == 'HALT': bad.append((i, 'halts'))
            ok, msg = cycler_check.check(c, json.loads(H[i][6]), 5e7)
            got[H[i][0]] += 1
            if ok is False: bad.append((i, msg))
    chk('every non-halting certificate of hlw is accepted by cycler_check (%s)' % dict(got), sum(got.values()) > 300 and not bad, bad[:3])

    # order independence over more than 511 machines (one memo tag cycle), with colliding small tables
    sub = codes[:700]
    A = run(sub, *small); B = run(list(reversed(sub)), *small)
    one = {}
    for c in sub[::35]: one.update(run([c], *small))
    chk('results do not depend on processing order or table reuse', all(A[i] == B[i] for i, _ in sub) and all(A[i] == one[i] for i in one))

    with gzip.open(os.path.join(ROOT, 'data', 'holdouts_389503.txt.gz'), 'rt') as f:
        L = [x.split()[0] for x in f.read().split('\n') if x.strip()]
    known = {299156: 3398524063, 299166: 10708158348, 299245: 27489368396, 299307: 2791790408479, 299319: 962389045738}
    K = run([(i, L[i - 1]) for i in known])
    chk('sweep setting halts the five known long halters at the known step counts',
        all(K[i][0] == '1' and int(K[i][1]) == s for i, s in known.items()), {i: K[i][:2] for i in known})
    shutil.rmtree(d)
    return 1 if fails else 0

def hlw_tests(check):
    main(check)

if __name__ == '__main__':
    sys.exit(main())
