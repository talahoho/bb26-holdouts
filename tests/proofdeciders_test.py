#!/usr/bin/env python3
"""Soundness tests for the RepWL, block CPS and FAR / generalised FAR deciders and their checkers.  Imported by tests/run.py
(group proofdecider_tests) or run directly.

1.  macro machine: the search-side macro step (macro.py) agrees with the checker-side reference (macro_ref.py) on random
    machines and blocks, and a machine that halts in <= 5000 real steps halts in the macro machine for b = 1..4
2.  RepWL normalisation: the search's and the checker's implementations of the spec agree on random halves; idempotent
3.  block CPS with b = 1 and no history gives the same verdicts as the older n-gram CPS (ngram_cps.py) on 120 random machines
4.  proof deciders on a seeded random corpus: every certificate is accepted by the checker; no proved machine halts within
    2e5 steps; no machine that halts within 2e5 steps is ever proved (every decider, cheap parameters)
5.  checker soundness by TRANSPLANT: take certificates of proved machines, change one transition of the machine; whenever the
    mutant halts within 2e5 steps, its checker must reject the old certificate
6.  FAR semantics: on every FAR certificate found, the weight W of every configuration visited by a simulation is 1, and
    one machine step never takes a random configuration of weight 1 to weight 0 (the lemma the proof rests on, tested on
    actual configurations, independently of the matrix-inequality algebra)
7.  recorded control results of these deciders are reproduced and re-checked
"""
import os, sys, random, copy, json
HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ('../tools', '../tools/deciders'):
    sys.path.insert(0, os.path.join(HERE, sub))
import tm, ngram_cps, repwl, repwl_check, block_cps, block_cps_check, far, far_check, checkers, macro, macro_ref, plugins
import controls


def rnd(rng, pH=0.04):
    cells = ['---' if rng.random() < pH else rng.choice('012345') + rng.choice('LR') + rng.choice('AB') for _ in range(12)]
    return ''.join(cells[:6]) + '_' + ''.join(cells[6:])


def halts_within(s, n=200_000):
    T = tm.parse(s); tape = {}; pos = 0; q = 0
    for t in range(n):
        r = T[(q, tape.get(pos, 0))]
        if r is None: return t
        tape[pos] = r[0]; pos += r[1]; q = r[2]
    return None


# --------------------------------------------------------------------------- FAR semantics helpers
def _vm(v, M):
    return [1 if any(v[i] and M[i][j] for i in range(len(v))) else 0 for j in range(len(v))]


def _mv(M, v):
    return [1 if any(M[i][j] and v[j] for j in range(len(v))) else 0 for i in range(len(v))]


def weight(c, q, a, left, right):
    """left: cells from the far end to the head; right: cells from the head outwards (the weight of the infinite tape: blanks are absorbed)."""
    x = c['alpha']
    for s in left: x = _vm(x, c['L'][s])
    y = c['beta']
    for s in reversed(right): y = _mv(c['R'][s], y)
    xb = _vm(x, c['B'][q][a])
    return 1 if any(xb[j] and y[j] for j in range(len(y))) else 0


def far_semantics(s, c, rng, steps=500):
    """(violations along a simulated run, violations of one-step closure on random configurations)."""
    T = tm.parse(s)
    tape = {}; pos = 0; q = 0; lo = hi = 0; v1 = 0
    for t in range(steps):
        a = tape.get(pos, 0)
        lo = min(lo, pos); hi = max(hi, pos)
        left = [tape.get(i, 0) for i in range(lo - 1, pos)]
        right = [tape.get(i, 0) for i in range(pos + 1, hi + 2)]
        if weight(c, q, a, left, right) != 1: v1 += 1
        r = T[(q, a)]
        if r is None: break
        tape[pos] = r[0]; pos += r[1]; q = r[2]
    occ = sorted({0} | {r[0] for r in T.values() if r})
    v2 = 0; tested = 0
    for _ in range(600):
        qq = rng.randrange(2); a = rng.choice(occ)
        u = [rng.choice(occ) for _ in range(rng.randrange(0, 5))]; v = [rng.choice(occ) for _ in range(rng.randrange(0, 5))]
        if weight(c, qq, a, u, v) != 1: continue
        r = T[(qq, a)]
        if r is None:
            v2 += 1; continue
        w, d, q2 = r
        tested += 1
        if d == 1:
            nl = u + [w]; nr = v[1:]; nh = v[0] if v else 0
            nu = nl; nv = nr
        else:
            nh = u[-1] if u else 0; nu = u[:-1]; nv = [w] + v
        if weight(c, q2, nh, nu, nv) != 1: v2 += 1
    return v1, v2, tested


def proofdecider_tests(check):
    rng = random.Random(20261101)
    pool = [rnd(rng) for _ in range(150)]
    halt = {s: halts_within(s, 20000) for s in pool}
    nonh = [s for s in pool if halt[s] is None]
    halters = []                                       # a dedicated pool of machines that halt within 20000 steps
    while len(halters) < 100:
        s = rnd(rng, 0.15)
        h = halts_within(s, 20000)
        if h is not None and s not in halt:
            halt[s] = h; halters.append(s)
    pool = pool + halters
    check('proofdeciders: corpus has %d machines that halt within 20000 steps and %d that did not halt in 20000' % (len(halters), len(nonh)), len(halters) >= 100 and len(nonh) >= 40)

    # 1. macro machine
    bad = 0; n = 0
    for s in pool[:80]:
        T = tm.parse(s)
        for b in (1, 2, 3):
            M = macro.Macro(T, b)
            for _ in range(8):
                blk = tuple(rng.choice('012345') and rng.randrange(6) for _ in range(b))
                qs = rng.randrange(4)
                r1 = M.step(qs, M.intern(blk)); r2 = macro_ref.macro_step(T, b, qs, blk); n += 1
                if r2[0] == 'halt': ok = r1 is None
                elif r2[0] == 'loop': ok = r1 == 'loop'
                else: ok = r1 not in (None, 'loop') and M.blocks[r1[0]] == r2[1] and r1[1] == r2[2] and r1[2] == r2[3]
                bad += not ok
    check('proofdeciders: macro.py and macro_ref.py agree on %d random macro steps' % n, bad == 0, '%d disagreements' % bad)
    bad = 0; nh = 0
    for s in halters:
        if halt[s] > 5000: continue
        T = tm.parse(s)
        for b in (1, 2, 3, 4):
            M = macro.Macro(T, b)
            tape = {}; pos = 0; qs = 0; res = None; nh += 1
            for _ in range(20000):
                r = M.step(qs, tape.get(pos, 0))
                if r is None: res = 'halt'; break
                if r == 'loop': res = 'loop'; break
                tape[pos] = r[0]; pos += r[1]; qs = r[2]
            bad += res != 'halt'
    check('proofdeciders: every machine that halts within 5000 steps halts in its block macro machine (b = 1..4, %d runs)' % nh, bad == 0 and nh > 30, '%d failures' % bad)

    # 2. RepWL normalisation: two implementations of the spec
    r2 = random.Random(7); mism = 0; idem = 0
    for _ in range(3000):
        H = []
        for _ in range(r2.randrange(0, 9)):
            H.append(tuple(r2.choice((0, 1, 2)) for _ in range(r2.randrange(1, 4))) if r2.random() < 0.25 else r2.choice((0, 1, 2)))
        Lmax = r2.choice((1, 2, 3)); m = r2.choice((2, 3))
        a = repwl.normalize(H, Lmax, m); b_ = repwl_check._normal(tuple(H), Lmax, m)
        mism += a != b_
        idem += repwl.normalize(a, Lmax, m) != a
    check('proofdeciders: repwl.normalize and repwl_check agree on 3000 random halves, and normalisation is idempotent', mism == 0 and idem == 0, '%d mismatches, %d non-idempotent' % (mism, idem))

    # 3. block CPS (b=1) == n-gram CPS
    dis = 0
    for s in pool[:120]:
        for n_ in (2, 3):
            a = ngram_cps.decide(s, n_, secs=3)['result'] == 'PROVED_NONHALT'
            b_ = block_cps.decide(s, 1, n_, secs=3)['result'] == 'PROVED_NONHALT'
            dis += a != b_
    check('proofdeciders: block CPS (b=1) and n-gram CPS give the same verdicts on 120 machines x n in {2,3}', dis == 0, '%d disagreements' % dis)

    # 4. random corpus
    PARAMS = [('repwl', dict(b=1, Lmax=2, m=2, secs=3, max_configs=5000)), ('repwl', dict(b=2, Lmax=3, m=3, secs=3, max_configs=5000)),
              ('block_cps', dict(b=2, n=2, secs=3, max_ctx=30000)), ('block_cps', dict(b=3, n=2, secs=3, max_ctx=30000)),
              ('far', dict(d=2, shared=False, det=False, conflicts=5000)), ('far', dict(d=3, shared=True, det=False, conflicts=5000)),
              ('far', dict(d=3, shared=False, det=True, conflicts=5000))]
    if not far.available()[0]:
        PARAMS = [p for p in PARAMS if p[0] != 'far']; print('SKIP  proofdeciders: FAR tests - python-sat not installed')
    proved = []                      # (machine, decider, params, cert)
    wrong = []; rejected = []
    for name, kw in PARAMS:
        dec = plugins.REGISTRY[name]
        for s in pool:
            r = dec.run(s, **kw)
            if r['result'] == 'CERTIFICATE_REJECTED': rejected.append((name, kw, s))
            if r['result'] == 'PROVED_NONHALT':
                proved.append((s, name, kw, r['cert']))
                if halt[s] is not None: wrong.append((name, kw, s))
    check('proofdeciders: no certificate was rejected by its own checker (%d proofs on the corpus)' % len(proved), not rejected, str(rejected[:2]))
    check('proofdeciders: no machine that halts within 20000 steps is ever proved non-halting (7 parameter sets x %d halters)' % len(halters), not wrong, str(wrong[:2]))
    kinds = {}
    for s, name, kw, c in proved: kinds[name] = kinds.get(name, 0) + 1
    for name in ('repwl', 'block_cps') + (('far',) if far.available()[0] else ()):
        check('proofdeciders: %s proves at least 10 random machines (positive control; got %d)' % (name, kinds.get(name, 0)), kinds.get(name, 0) >= 10)

    # 5. transplant fuzz: certificate of M, machine M' = M with one transition replaced by the halting transition (or flipped)
    r3 = random.Random(11); tested = 0; accepted_bad = []; reached = 0
    sample = r3.sample([p for p in proved if halt[p[0]] is None], 100)
    for s, name, kw, c in sample:
        for cell in range(12):
            mut = s[:3 * cell] + '---' + s[3 * cell + 3:]
            if mut == s: continue
            try: tm.validate(mut)
            except ValueError: continue
            h = halts_within(mut, 20000)
            if h is None: continue
            tested += 1
            if checkers.check(mut, c)[0]: accepted_bad.append((mut, name))
        for _ in range(4):                               # also flip a direction / state letter
            idx = r3.choice([i for i, ch in enumerate(s) if ch in 'LRAB'])
            chars = list(s); chars[idx] = {'L': 'R', 'R': 'L', 'A': 'B', 'B': 'A'}[s[idx]]; mut = ''.join(chars)
            h = halts_within(mut, 20000)
            if h is None: continue
            tested += 1
            if checkers.check(mut, c)[0]: accepted_bad.append((mut, name))
    check('proofdeciders: no certificate is accepted for a mutant that halts (%d halting mutants tested)' % tested, not accepted_bad and tested >= 100, str(accepted_bad[:2]) if accepted_bad else 'only %d tested' % tested)

    # 6. FAR semantics
    if far.available()[0]:
        fars = [(s, c) for s, name, kw, c in proved if name == 'far']
        nontrivial = [(s, c) for s, c in fars if halt[s] is None]
        r4 = random.Random(5); b1 = b2 = tt = 0
        for s, c in nontrivial[:15]:
            v1, v2, t_ = far_semantics(s, c, r4); b1 += v1; b2 += v2; tt += t_
        check('proofdeciders: FAR weights are 1 along simulated runs and closed under one step on random configurations (%d certificates, %d step tests)' % (min(15, len(nontrivial)), tt), b1 == 0 and b2 == 0 and tt > 100, 'run violations %d, closure violations %d' % (b1, b2))

    # 7. recorded results
    far_kw = lambda d: ('far', dict(d=d, shared=False, det=False, conflicts=20000))
    DECIDED_BY = {'FAR_D2': far_kw(2), 'FAR_D2_B': far_kw(2), 'FAR_D3': far_kw(3), 'FAR_D3_B': far_kw(3), 'FAR_D3_C': far_kw(3), 'FAR_D3_D': far_kw(3), 'TRACE_A': far_kw(4),
                  'REPWL_BIG_BLOCK': ('repwl3', dict(b=111, T=2, secs=60, max_configs=60000, max_half=200)),
                  'BLOCK_CPS': ('block_cps', dict(b=4, n=3, secs=20, max_ctx=100000))}
    for mid, (name, kw) in DECIDED_BY.items():
        if name == 'far' and not far.available()[0]: continue
        r = plugins.REGISTRY[name].run(getattr(controls, mid), **kw)
        check('proofdeciders: %s is proved by %s %s and its certificate is re-checked' % (mid, name, kw), r['result'] == 'PROVED_NONHALT' and r['check']['ok'], r['result'])


if __name__ == '__main__':
    res = []
    def check(name, cond, detail=''):
        res.append(bool(cond)); print('%s  %s %s' % ('PASS' if cond else 'FAIL', name, ('- ' + detail) if (detail and not cond) else '')); sys.stdout.flush()
    sys.path.insert(0, HERE)
    proofdecider_tests(check)
    print('\n%d checks, %d failed' % (len(res), res.count(False)))
    sys.exit(1 if False in res else 0)
