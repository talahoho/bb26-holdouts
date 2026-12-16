"""Tests for tools/fast2.c (the faster plain simulator): same halting step count as tools/fast.c on random machines (halting and not),
same verdict for non-halting runs cut at a step limit, exact limits (maxsteps = halt step is no halt, +1 is a halt), and known long halters
at their recorded step counts (data/halters.txt, smallest 4 above 1e8)."""
import os, sys, re, random, subprocess, tempfile, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def rand_machine(R):
    cells = ['%d%s%s' % (R.randrange(6), R.choice('LR'), R.choice('AB')) for _ in range(12)]
    cells[R.randrange(0, 12)] = '---'
    return ''.join(cells[:6]) + '_' + ''.join(cells[6:])

def fast2_tests(check):
    main(check)

def main(check=None):
    fails = []
    def chk(name, cond, detail=''):
        if check: return check(name, cond, detail)
        print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else '  ' + str(detail)))
        if not cond: fails.append(name)
    d = tempfile.mkdtemp(); cc = shutil.which('gcc') or 'cc'
    subprocess.run([cc, '-O3', '-o', d + '/fast', os.path.join(ROOT, 'tools', 'fast.c')], check=True)
    subprocess.run([cc, '-O3', '-o', d + '/fast2', os.path.join(ROOT, 'tools', 'fast2.c')], check=True)
    def run(exe, code, n):
        f = d + '/m.txt'; open(f, 'w').write(code + '\n')
        a = [d + '/' + exe, f, str(n)] + (['-'] if exe == 'fast' else [])
        o = subprocess.run(a, capture_output=True, text=True, timeout=600).stdout
        m = re.match(r'HALT at step (\d+)', o)
        return int(m[1]) if m else (None if 'no halt' in o else 'ERR ' + o[:40])
    R = random.Random(20261216); bad = []; halts = 0; nh = 0
    for _ in range(3000):
        c = rand_machine(R); a = run('fast', c, 2e6); b = run('fast2', c, 2e6)
        halts += a is not None
        if a != b: bad.append((c, a, b))
    chk('fast2 agrees with fast.c on 3000 random machines (%d halt within 2e6 steps)' % halts, not bad and halts > 300, bad[:3])
    # exact limit behaviour
    bad = []; k = 0
    for _ in range(400):
        c = rand_machine(R); a = run('fast', c, 1e5)
        if a:
            k += 1
            if run('fast2', c, a) is not None or run('fast2', c, a + 1) != a: bad.append((c, a))
    chk('fast2: maxsteps = halt step gives no halt, +1 gives the halt (%d machines)' % k, not bad and k > 20, bad[:3])
    # known long halters
    H = [l.split() for l in open(os.path.join(ROOT, 'data', 'halters.txt')).read().splitlines()[1:] if l.strip()]
    H = sorted([h for h in H if 1e8 < int(h[2]) < 4e8], key=lambda h: int(h[2]))[:4]
    bad = [(h[0], int(h[2]), run('fast2', h[1], int(h[2]) + 5)) for h in H if run('fast2', h[1], int(h[2]) + 5) != int(h[2])]
    chk('fast2 reproduces 4 recorded halters between 1e8 and 4e8 steps', len(H) == 4 and not bad, bad)
    # non-halting machines proved by certificate never report a halt
    P = [l.split('\t') for l in open(os.path.join(ROOT, 'data', 'nonhalting_proved_far.tsv')).read().splitlines()[1:200]]
    bad = [p[0] for p in P[:60] if run('fast2', p[1], 3e6) is not None]
    chk('fast2 reports no halt for 60 machines proved non-halting', not bad, bad)
    shutil.rmtree(d, ignore_errors=True)
    return fails

if __name__ == '__main__':
    sys.exit(1 if main() else 0)
