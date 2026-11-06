#!/usr/bin/env python3
"""Tests for RepWL with modular exponents (tools/deciders/repwlmod.py, my own variant) and its independent checker (repwlmod_check.py).  Imported by tests/run.py
(group repwlmod_group) or run directly.  There is no external reference for this variant, so the evidence is internal:

 1. REDUCTION: with modulus 1 the search is identical (same verdict, same number of configs) to repwl3, which is validated against the published method
 2. spec agreement: normal form / push / take of the search agree with the checker's own implementations on random halves; normal form is idempotent
 3. SOUNDNESS corpus: every certificate found is accepted by the checker; no machine that halts within 1e5 steps is proved
 4. SEMANTICS: along simulated runs of proved machines the real configuration is matched, at every block crossing, by a regular-expression reading of the items
    (exact: s^k; modular: s^(T+j) (s^m)* with j = (r - T) mod m), independent of the closure algebra
 5. TRANSPLANT: certificates applied to mutants that halt within 1e5 steps are rejected
 6. ADDED POWER: machines proved with a modulus > 1 but not with modulus 1 at the same (b, T) exist in the corpus (so the modulus is not decoration)
"""
import os, sys, random, copy, re
HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ('../tools', '../tools/deciders'):
    sys.path.insert(0, os.path.join(HERE, sub))
import tm, repwl3, repwlmod, repwlmod_check
from repwl3_test import rnd, halts_within


def half_regex(H, Tk, m):
    parts = []
    for s, k, p in H:
        c = re.escape(chr(1000 + s))
        if p == 0: parts.append('(?:%s){%d}' % (c, k))
        else:
            j = (k - Tk) % m
            parts.append('(?:%s){%d}(?:(?:%s){%d})*' % (c, Tk + j, c, m))
    return re.compile(''.join(parts) + '(?:%s)*' % re.escape(chr(1000)))


def semantics(string, cert, steps=3000):
    nq, nk, T = repwlmod_check.parse_machine(string)
    b = cert['b']; Tk = cert['T']; m = cert['m']
    blocks = [tuple(x) for x in cert['blocks']]; bidx = {x: i for i, x in enumerate(blocks)}
    by = {}
    for qs, a, L, R in cert['configs']:
        by.setdefault((qs, a), []).append((half_regex([tuple(i) for i in L], Tk, m), half_regex([tuple(i) for i in R], Tk, m)))
    tape = {}; pos = 0; q = 0; bad = crossings = 0
    def blk_at(x): return bidx.get(tuple(tape.get(x * b + i, 0) for i in range(b)))
    def check_here(e, j):
        nonlocal bad, crossings
        crossings += 1
        cells = list(tape) + [pos]; jl, jh = min(cells) // b - 1, max(cells) // b + 1
        ids_l = [blk_at(x) for x in range(j - 1, jl - 1, -1)]; ids_r = [blk_at(x) for x in range(j + 1, jh + 1)]; a = blk_at(j)
        if a is None or None in ids_l or None in ids_r: bad += 1; return
        left = ''.join(chr(1000 + i) for i in ids_l); right = ''.join(chr(1000 + i) for i in ids_r)
        if not any(lr.fullmatch(left) and rr.fullmatch(right) for lr, rr in by.get((2 * q + e, a), [])): bad += 1
    check_here(0, 0)
    for _ in range(steps):
        r = T[(q, tape.get(pos, 0))]
        if r is None: return bad + 1000, crossings
        j0 = pos // b; tape[pos] = r[0]; pos += r[1]; q = r[2]
        if pos // b != j0: check_here(0 if r[1] == 1 else 1, pos // b)
    return bad, crossings


def repwlmod_tests(check):
    rng = random.Random(20261106)
    # ---------------------------------------------------------------- 1
    same = n = 0
    for _ in range(120):
        s = rnd(rng, 2, 6, 0.04); b = rng.choice((1, 2, 3)); T = rng.choice((2, 3))
        a = repwl3.decide(s, b=b, T=T, max_configs=3000, max_half=40, secs=3); c = repwlmod.decide(s, b=b, T=T, m=1, max_configs=3000, max_half=40, secs=3)
        n += 1; same += (a['result'] == c['result'] and a['configs'] == c['configs'])
    check('repwlmod 1: with modulus 1 the search equals repwl3 (verdict and config count) on %d random machines (%d identical)' % (n, same), same == n, '%d of %d' % (same, n))
    # ---------------------------------------------------------------- 2
    ok = 0; trials = 3000
    for _ in range(trials):
        T = rng.choice((2, 3, 4)); m = rng.choice((1, 2, 3, 4, 6)); N = 4
        H = []
        for _ in range(rng.randrange(0, 5)):
            s = rng.randrange(N)
            if rng.random() < 0.5: H.append((s, rng.randrange(1, T), 0))
            else: H.append((s, rng.randrange(m), 1))
        H = tuple(H); w = rng.randrange(N)
        a = repwlmod.normal(H, T, m); b = repwlmod_check.normal(H, T, m)
        good = a == b and repwlmod.normal(a, T, m) == a
        Hn = a
        if Hn:
            good = good and repwlmod.take(Hn, T, m) == repwlmod_check.take(Hn, T, m)
            good = good and repwlmod.push(Hn, w, T, m) == repwlmod_check.normal(((w, 1, 0),) + Hn, T, m)
        ok += good
    check('repwlmod 2: normal form, push and take of the search agree with the checker on %d random halves (and are idempotent)' % trials, ok == trials, '%d of %d' % (ok, trials))
    # ---------------------------------------------------------------- 3
    found = []; halters = 0; bad_cert = 0; halted_proved = 0; corpus = 0; added = []
    for i in range(300):
        nS, nK = rng.choice(((2, 6), (3, 3), (5, 2), (4, 2)))
        s = rnd(rng, nS, nK, 0.04); corpus += 1
        h = halts_within(s); halters += h is not None
        b = rng.choice((1, 1, 2)); T = rng.choice((2, 3)); m = rng.choice((2, 3, 4))
        d = repwlmod.decide(s, b=b, T=T, m=m, max_configs=4000, max_half=40, secs=3)
        if d['result'] == 'PROVED_NONHALT':
            if h is not None: halted_proved += 1
            if repwlmod_check.check(s, d['cert'])[0]:
                found.append((s, d['cert']))
                d1 = repwlmod.decide(s, b=b, T=T, m=1, max_configs=4000, max_half=40, secs=3)
                if d1['result'] != 'PROVED_NONHALT': added.append(s)
            else: bad_cert += 1
    check('repwlmod 3: %d random machines (%d halt within 1e5 steps): every certificate found (%d) is accepted by the checker' % (corpus, halters, len(found) + bad_cert), bad_cert == 0 and len(found) >= 60, 'bad %d, found %d' % (bad_cert, len(found)))
    check('repwlmod 3: no machine that halts within 1e5 steps is proved', halted_proved == 0 and halters >= 15, '%d proved, %d halters' % (halted_proved, halters))
    # ---------------------------------------------------------------- 4
    sb = sc = 0
    for s, c in sorted(found, key=lambda x: -len(x[1]['configs']))[:12] + found[:8]:
        v, k = semantics(s, c); sb += v; sc += k
    check('repwlmod 4: along simulated runs of proved machines (%d block crossings) every real configuration is matched by a listed config' % sc, sb == 0 and sc > 300, 'bad %d, crossings %d' % (sb, sc))
    # ---------------------------------------------------------------- 5
    tried = accepted = 0
    for s, c in found:
        nq, nk, Tm = repwl3.parse_machine(s); rows_ = s.split('_')
        for _ in range(8):
            q = rng.randrange(nq); a = rng.randrange(nk); cell = rows_[q][3 * a:3 * a + 3]; row = list(rows_)
            new = rng.choice(['%d%s%s' % (rng.randrange(nk), rng.choice('LR'), rng.choice('ABCDEF'[:nq])) for _ in range(4)] + ['---'])
            if new == cell: continue
            row[q] = row[q][:3 * a] + new + row[q][3 * a + 3:]; m2 = '_'.join(row)
            if halts_within(m2) is None: continue
            tried += 1; accepted += repwlmod_check.check(m2, c)[0]
        if tried >= 80: break
    check('repwlmod 5: transplanting certificates onto %d halting mutants: none accepted' % tried, accepted == 0 and tried >= 30, 'tried %d, accepted %d' % (tried, accepted))
    # ---------------------------------------------------------------- 6
    A = '2LB1RA1RC_2RA0RC1LC_0LB2LC1LA'; B = '1LC0RE_1RA0RC_1RB1RE_1LD0LB_0RD0LA'     # found by a random hunt of 6000 machines (b=1, T=2)
    res = []
    for mach in (A, B):
        p2 = repwlmod.decide(mach, b=1, T=2, m=2, max_configs=20000, max_half=60, secs=10)
        p1 = repwlmod.decide(mach, b=1, T=2, m=1, max_configs=20000, max_half=60, secs=10)
        res.append(p2['result'] == 'PROVED_NONHALT' and repwlmod_check.check(mach, p2['cert'])[0] and p1['result'] != 'PROVED_NONHALT')
    check('repwlmod 6: two machines (a 3-state 3-symbol and a 5-state 2-symbol one) are proved with modulus 2 but not with modulus 1 at b = 1, T = 2', all(res), str(res))
    return []


if __name__ == '__main__':
    res = []
    def check(name, cond, detail=''):
        res.append(bool(cond)); print('PASS ' if cond else 'FAIL ', name, '' if cond else detail, flush=True)
    import time
    t0 = time.time(); repwlmod_tests(check)
    print('\n%d checks, %d failed (%.0f s)' % (len(res), res.count(False), time.time() - t0))
    sys.exit(1 if False in res else 0)
