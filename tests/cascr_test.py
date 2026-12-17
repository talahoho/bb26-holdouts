"""Tests for tools/cascr.cpp (Cascade window memo + chain rule + adaptive radius): exact halting step count equal to tools/fast.c on random
machines for fixed radii and for the adaptive tournament, with the chain rule on and off; the chain rule actually fires on recorded long halters
and still gives their recorded step counts; no halt is ever reported for machines proved non-halting."""
import os, sys, re, random, subprocess, tempfile, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def rand_machine(R):
    cells = ['%d%s%s' % (R.randrange(6), R.choice('LR'), R.choice('AB')) for _ in range(12)]
    cells[R.randrange(0, 12)] = '---'
    return ''.join(cells[:6]) + '_' + ''.join(cells[6:])

def cascr_tests(check):
    main(check)

def main(check=None):
    fails = []
    def chk(name, cond, detail=''):
        if check: return check(name, cond, detail)
        print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else '  ' + str(detail)))
        if not cond: fails.append(name)
    d = tempfile.mkdtemp(); cc = shutil.which('gcc') or 'cc'
    subprocess.run([cc, '-O3', '-o', d + '/fast', os.path.join(ROOT, 'tools', 'fast.c')], check=True)
    subprocess.run(['g++', '-O3', '-o', d + '/cascr', os.path.join(ROOT, 'tools', 'cascr.cpp')], check=True)
    def plain(code, n):
        f = d + '/m.txt'; open(f, 'w').write(code + '\n')
        o = subprocess.run([d + '/fast', f, str(n), '-'], capture_output=True, text=True, timeout=600).stdout
        m = re.match(r'HALT at step (\d+)', o)
        return int(m[1]) if m else None
    def casc(code, secs, kmin, kmax, fixk, rule):
        o = subprocess.run([d + '/cascr', code, str(secs), str(kmin), str(kmax), '20', str(fixk), str(rule)], capture_output=True, text=True, timeout=600).stdout
        m = re.search(r'status=(\d+) steps=(\d+) .*chains=(\d+)', o)
        return (int(m[1]), int(m[2]), int(m[3])) if m else ('ERR ' + o[:60], 0, 0)
    R = random.Random(20261217)
    for name, args in [('fixed k=6, rule on', (6, 6, 6, 1)), ('fixed k=9, rule off', (9, 9, 9, 0)), ('fixed k=12, rule on', (12, 12, 12, 1)), ('tournament k 6..16, rule on', (6, 16, 0, 1))]:
        bad = []; halts = 0
        for _ in range(250):
            c = rand_machine(R); a = plain(c, 3e7)
            if a is None: continue
            halts += 1
            st, s, _ch = casc(c, 5, *args)
            if st != 1 or s != a: bad.append((c, a, st, s))
        chk('cascr (%s) equals fast.c halt steps on %d random halting machines' % (name, halts), not bad and halts > 20, bad[:3])
    H = [l.split() for l in open(os.path.join(ROOT, 'data', 'halters.txt')).read().splitlines()[1:] if l.strip()]
    H = sorted([h for h in H if 5e7 < int(h[2]) < 3e9], key=lambda h: int(h[2]))
    R.shuffle(H); H = H[:25]; bad = []; fired = 0
    for h in H:
        for k in (11, 14):
            st, s, ch = casc(h[1], 60, k, k, k, 1)
            fired += ch > 0
            if st != 1 or s != int(h[2]): bad.append((h[0], k, st, s, h[2]))
    chk('cascr reproduces 25 recorded halters (5e7..3e9 steps) at k=11 and 14; chain rule fired in %d of 50 runs' % fired, not bad and fired >= 5, bad[:3])
    P = [l.split('\t') for l in open(os.path.join(ROOT, 'data', 'nonhalting_proved_far.tsv')).read().splitlines()[1:200]]
    bad = [p[0] for p in P[:50] if casc(p[1], 1, 6, 16, 0, 1)[0] == 1]
    chk('cascr reports no halt for 50 machines proved non-halting', not bad, bad)
    shutil.rmtree(d, ignore_errors=True)
    return fails

if __name__ == '__main__':
    sys.exit(1 if main() else 0)
