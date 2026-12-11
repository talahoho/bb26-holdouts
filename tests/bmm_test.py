#!/usr/bin/env python3
"""Soundness test of sweeps/bmm_sweep/src/bmm.cpp: halt step counts against a plain simulator on random machines, and
known halters of data/halters.txt against their recorded step counts."""
import os, random, shutil, subprocess, sys, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
BOUND = 200000

def plain(code, bound):
    T = [[None if r[3*a] == '-' else (int(r[3*a]), 1 if r[3*a+1] == 'R' else -1, ord(r[3*a+2]) - 65) for a in range(6)] for r in code.split('_')]
    tape = {}; p = q = n = 0
    while n <= bound:
        t = T[q][tape.get(p, 0)]
        if t is None: return n
        tape[p] = t[0]; p += t[1]; q = t[2]; n += 1
    return None

def rand_machine(R):
    cells = ['%d%s%s' % (R.randrange(6), R.choice('LR'), R.choice('AB')) for _ in range(12)]
    cells[0] = '1RB'
    cells[R.randrange(1, 12)] = '---'
    return ''.join(cells[:6]) + '_' + ''.join(cells[6:])

def main(check=None):
    tmp = tempfile.mkdtemp(); exe = os.path.join(tmp, 'bmm')
    cxx = shutil.which('clang++') or 'g++'
    subprocess.run([cxx, '-O2', '-o', exe, os.path.join(ROOT, 'sweeps', 'bmm_sweep', 'src', 'bmm.cpp')], check=True, capture_output=True)
    def batch(b, ph, mm, codes):
        out = subprocess.run([exe, 'batch', str(b), str(ph), str(mm)], input=''.join('%d %s\n' % (i, c) for i, c in enumerate(codes)),
                             capture_output=True, text=True, check=True).stdout
        return [l.split('\t') for l in out.split('\n') if l]
    R = random.Random(7); codes = [rand_machine(R) for _ in range(1500)]
    truth = [plain(c, BOUND) for c in codes]
    halts = sum(t is not None for t in truth); bad = 0; found = 0
    for b, ph in [(1, 0), (2, 1), (3, 0), (5, 4), (8, 3), (13, 0), (24, 12), (24, 23)]:
        for c, t, r in zip(codes, truth, batch(b, ph, 3000, codes)):
            st, steps = int(r[1]), int(r[2])
            if st == 1:
                found += 1
                bad += (t != steps) if steps <= BOUND else (t is not None)
            elif st == 5:                      # run-away claim: the plain run must not halt
                bad += t is not None
            else:
                bad += t is not None and steps > t     # never simulate past a halt
    print('random machines: %d, halting within %d: %d, bmm halts: %d, disagreements: %d' % (len(codes), BOUND, halts, found, bad))
    assert halts > 100 and found > 100 and bad == 0
    if check: check('bmm: %d halts on random machines agree with plain simulation' % found, True)
    known = {}
    with open(os.path.join(ROOT, 'data', 'halters.txt')) as f:
        for l in f:
            p = l.split()
            if p and p[0].isdigit(): known[p[1]] = int(p[2])
    K = list(known)[:60]; got = 0
    for c, r in zip(K, batch(24, 12, 3000000, K)):
        if r[1] == '1': got += 1; assert int(r[2]) == known[c], (c, r[2], known[c])
        else: assert int(r[2]) <= known[c], (c, 'simulated past the halt')
    print('known halters: %d of %d reproduced with the recorded step count' % (got, len(K)))
    assert got >= 3
    shutil.rmtree(tmp)
    if check: check('bmm: known halters reproduce their recorded step counts (%d of %d)' % (got, len(K)), True)
    print('PASS')

if __name__ == '__main__':
    main()


def bmm_tests(check):
    main(check)
