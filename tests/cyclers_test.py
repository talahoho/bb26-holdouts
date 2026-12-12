#!/usr/bin/env python3
"""Tests of the certified non-halting detectors (run-away over blank tape, in-place cycles, translated cycles / Lin recurrence):
tools/cyc.c (plain), tools/hl2.cpp (hashlife), sweeps/bmm_sweep/src/bmm.cpp (block macro machine), certificates re-checked by
tools/cycler_check.py (an independent replay).  Positive controls: random machines of every kind, the four machines that
the bmm sweep saw running away (149809, 161372, 211174, 286035).  Negative controls: known halters, corrupted certificates
(wrong offset, period, direction, step), and the checker's refusal of a non-run-away at one step before the run-away."""
import os, sys, re, json, random, shutil, subprocess, tempfile, collections
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import cycler_check as cc, tm

RUNAWAY4 = {149809: 168149446, 161372: 157528917, 211174: None, 286035: None}     # first step the plain detector fires (None: too long to replay here)


def rand_machine(R):
    cells = ['%d%s%s' % (R.randrange(6), R.choice('LR'), R.choice('AB')) for _ in range(12)]
    cells[0] = '1RB'; cells[R.randrange(1, 12)] = '---'
    return ''.join(cells[:6]) + '_' + ''.join(cells[6:])


def plain_halt(code, bound):
    T = [[None if r[3 * a] == '-' else (int(r[3 * a]), 1 if r[3 * a + 1] == 'R' else -1, ord(r[3 * a + 2]) - 65) for a in range(6)] for r in code.split('_')]
    tape = {}; p = q = n = 0
    while n <= bound:
        t = T[q][tape.get(p, 0)]
        if t is None: return n
        tape[p] = t[0]; p += t[1]; q = t[2]; n += 1
    return None


def main(check=None):
    def chk(name, cond, detail=''):
        print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else ' - ' + str(detail)))
        if check: check(name, cond, detail)
        assert cond, (name, detail)
    tmp = tempfile.mkdtemp(); cxx = shutil.which('g++') or shutil.which('clang++')
    cyc, hl2, bmm = (os.path.join(tmp, n) for n in ('cyc', 'hl2', 'bmm'))
    subprocess.run([shutil.which('gcc') or 'cc', '-O2', '-w', '-o', cyc, os.path.join(ROOT, 'tools', 'cyc.c')], check=True, capture_output=True)
    subprocess.run([cxx, '-O2', '-w', '-o', hl2, os.path.join(ROOT, 'tools', 'hl2.cpp')], check=True, capture_output=True)
    subprocess.run([cxx, '-O2', '-w', '-o', bmm, os.path.join(ROOT, 'sweeps', 'bmm_sweep', 'src', 'bmm.cpp')], check=True, capture_output=True)
    R = random.Random(11); codes = [rand_machine(R) for _ in range(4000)]
    inp = ''.join('%d %s\n' % (i, c) for i, c in enumerate(codes))
    out = subprocess.run([cyc, 'batch', '2e5'], input=inp, capture_output=True, text=True, check=True).stdout
    res = {}; kinds = collections.Counter()
    for l in out.splitlines():
        i, r = l.split('\t'); k = re.search(r'kind=(\w+)', r).group(1); res[int(i)] = (k, r); kinds[k] += 1
    print('cyc on %d random machines:' % len(codes), dict(kinds))
    chk('cyc finds all three kinds and halts on random machines', all(kinds[k] > 20 for k in ('HALT', 'RUNAWAY', 'INPLACE', 'TRANSLATED')), dict(kinds))
    # every certificate accepted by the independent checker
    bad = 0; nc = 0
    for i, (k, r) in res.items():
        m = re.search(r'cert=(\{.*\})', r)
        if m:
            nc += 1; ok, msg = cc.check(codes[i], json.loads(m.group(1)), 1e9); bad += ok is not True
    chk('cyc: all %d certificates accepted by cycler_check' % nc, bad == 0 and nc > 1000, bad)
    # halts agree with a plain python simulator; no non-halting claim on a machine that halts within the bound
    wrong = 0; seen = 0
    for i in range(0, 600):
        ph = plain_halt(codes[i], 200000); k, r = res[i]
        if ph is not None:
            seen += 1; wrong += not (k == 'HALT' and int(re.search(r'steps=(\d+)', r).group(1)) == ph)
        else: wrong += k == 'HALT'
    chk('cyc: halting machines and step counts agree with a plain python simulator (%d halters)' % seen, wrong == 0 and seen > 50, wrong)
    # exact minimal preperiod of in-place cycles: the certificate one step earlier must be refused
    n = bad = 0
    for i, (k, r) in res.items():
        if k == 'INPLACE':
            c = json.loads(re.search(r'cert=(\{.*\})', r).group(1))
            if c['t1'] > 0 and 'mu_exact=1' in r:
                n += 1; bad += cc.check(codes[i], {**c, 't1': c['t1'] - 1})[0] is True
    chk('cyc: INPLACE preperiod is minimal (%d cases, certificate at mu-1 refused)' % n, n > 20 and bad == 0, bad)
    # corrupted certificates are refused
    tot = acc = 0
    for i, (k, r) in list(res.items()):
        m = re.search(r'cert=(\{.*\})', r)
        if not m: continue
        c = json.loads(m.group(1))
        if k == 'RUNAWAY' and c['t'] > 0: variants = [{**c, 'dir': -c['dir']}, {**c, 'state': 1 - c['state']}]   # (t-1 / t+1 can still be valid run-aways: onset is only the first FRONTIER step)
        elif k == 'INPLACE' and c['period'] > 1: variants = [{**c, 'period': c['period'] + 1}]
        elif k == 'TRANSLATED': variants = [{**c, 'offset': c['offset'] + 1}, {**c, 'dir': -c['dir']}, {**c, 'period': c['period'] + 1}]
        else: continue
        if tot > 1500: break
        for v in variants:
            tot += 1; acc += cc.check(codes[i], v)[0] is True
    chk('checker refuses corrupted certificates (%d variants, %d accepted)' % (tot, acc), tot > 300 and acc <= tot * 0.005, (tot, acc))
    # known halters are never flagged non-halting
    hs = [l.split() for l in open(os.path.join(ROOT, 'data', 'halters.txt')).read().splitlines()[1:] if l.strip()]
    hs = sorted((h for h in hs if int(h[2]) < 1.2e9), key=lambda h: int(h[2]))[:6]; ok = 0   # the list's halters start at 1.4e8 steps
    for hid, code, steps in hs:
        r = subprocess.run([cyc, 'run', code, '1.3e9'], capture_output=True, text=True).stdout
        ok += ('kind=HALT steps=%s ' % steps) in r
    chk('cyc: %d known halters reproduce their step counts and are not flagged' % len(hs), ok == len(hs) and len(hs) > 5, (ok, len(hs)))
    # the four run-away machines of the bmm sweep: all three engines
    for mid, t0 in RUNAWAY4.items():
        code = tm.from_list(mid)
        b = subprocess.run([bmm, 'run', '24', '12', '17000000', code], capture_output=True, text=True).stdout.rstrip('\n').split('\t')
        chk('bmm: machine %d is a certified run-away (status 5, certificate present)' % mid, b[1] == '5' and b[6].startswith('{"kind":"runaway"'), b)
        h = subprocess.run([hl2, code, '60'], capture_output=True, text=True).stdout
        chk('hl2: machine %d is a certified run-away (status 5)' % mid, 'status=5' in h and 'CERT {"kind":"runaway"' in h, h[:200])
        if t0:
            ok1, msg = cc.check(code, json.loads(b[6]), 1e9)
            ok2, msg2 = cc.check(code, json.loads(re.search(r'CERT (\{.*\})', h).group(1)), 1e9)
            c = subprocess.run([cyc, 'run', code, '3e8'], capture_output=True, text=True).stdout
            chk('machine %d: plain cyc fires at step %d; bmm and hl2 certificates replay and are accepted' % (mid, t0),
                ('kind=RUNAWAY steps=%d ' % t0) in c and ok1 is True and ok2 is True, (c[:120], msg, msg2))
            chk('machine %d: certificate one step before the run-away is refused' % mid, cc.check(code, {'kind': 'runaway', 't': t0 - 1, 'dir': -1}, 1e9)[0] is False)
    # engines agree with plain cyc on random machines (kind of the non-halting behaviour; certificates accepted)
    agree = tot = 0
    for kind in ('RUNAWAY', 'INPLACE', 'TRANSLATED'):
        for i in [i for i, (k, r) in res.items() if k == kind][:12]:
            h = subprocess.run([hl2, codes[i], '5'], capture_output=True, text=True).stdout
            m = re.search(r'CERT (\{.*\})', h); tot += 1
            agree += bool(m) and cc.check(codes[i], json.loads(m.group(1)), 1e9)[0] is not False
    chk('hl2 detects the non-halting kinds that cyc finds (%d of %d, no certificate rejected)' % (agree, tot), agree == tot, (agree, tot))
    for b_, ph_ in ((24, 12), (3, 1)):
        o = subprocess.run([bmm, 'batch', str(b_), str(ph_), '20000'], input=inp, capture_output=True, text=True, check=True).stdout
        rej = nh = hb = 0
        for l in o.splitlines():
            f = l.split('\t'); i = int(f[0])
            if f[1] in '567':
                nh += 1; ok, _ = cc.check(codes[i], json.loads(f[6]), 1e9); rej += ok is not True
                hb += res[i][0] == 'HALT'
        chk('bmm (b=%d): %d non-halting certificates all accepted, none on machines that halt' % (b_, nh), nh > 1000 and rej == 0 and hb == 0, (nh, rej, hb))
    shutil.rmtree(tmp)
    print('PASS')


if __name__ == '__main__':
    main()


def cyclers_tests(check):
    main(check)
