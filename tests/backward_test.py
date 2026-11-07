#!/usr/bin/env python3
"""Tests for the D4 backward-reasoning decider (tools/deciders/backward.py) and its independent checker (backward_check.py).  Imported by tests/run.py
(group backward_group) or run directly.  There is no external reference implementation for this variant (the BB(5) backward-reasoning decider is a
different, 2-symbol, depth-limited search), so the evidence is internal:

 1. CLOSURE AGREEMENT: on random machines (also 3 states / 3 symbols and 5 states / 2 symbols) the closure computed by the search, with the start condition
    switched off, is accepted by the checker's closure conditions (1) and (2): the two predecessor functions agree
 2. SOUNDNESS corpus: every certificate found is accepted by the checker; no machine that halts within 1e5 steps is proved
 3. SEMANTICS: along the simulated run of a machine that halts, every configuration (including the halting one) is matched by a pattern of the closure
    (the closure contains the whole run, which is what makes the start condition meaningful)
 4. TRANSPLANT: a certificate of a proved machine applied to a mutant that halts within 1e5 steps is rejected
 5. MONOTONE IN k: if a machine is proved at radius k it is proved at k+1 (a finer abstraction never loses a proof)
 6. EXACT HITS: the start condition is what fails on halting machines: for machines that halt, the closure matches the start at every radius tried
"""
import os, sys, random, copy
HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ('../tools', '../tools/deciders'):
    sys.path.insert(0, os.path.join(HERE, sub))
import tm, backward, backward_check, repwl3
from repwl3_test import rnd, halts_within


def matches(pat, state, head, tape, pos):
    s, L, c, R = pat
    if s != state or c != tape.get(pos, 0):
        return False
    for i, x in enumerate(L):
        if x is not None and tape.get(pos - 1 - i, 0) != x: return False
    for i, x in enumerate(R):
        if x is not None and tape.get(pos + 1 + i, 0) != x: return False
    return True


def backward_tests(check):
    rng = random.Random(20261107)
    shapes = ((2, 6), (2, 6), (3, 3), (5, 2))
    # ---------------------------------------------------------------- 1
    n = agree = 0
    for _ in range(150):
        nS, nK = rng.choice(shapes); s = rnd(rng, nS, nK, 0.1); k = rng.choice((1, 2, 3))
        keep = []
        d = backward.decide(s, k=k, max_patterns=20000, secs=3, stop_at_start=False, _keep=keep)
        if d['result'] == 'LIMIT': continue
        H = keep[0]; cert = {'kind': 'backward', 'k': k, 'patterns': [[a, list(L), c, list(R)] for (a, L, c, R) in H]}
        n += 1; agree += backward_check.check(s, cert, require_start_excluded=False)[0]
    check('backward 1: the closure of the search is accepted by the checker\'s closure conditions on %d random machines (%d)' % (n, agree), n >= 100 and agree == n, '%d of %d' % (agree, n))
    # ---------------------------------------------------------------- 2
    found = []; halters = 0; bad_cert = 0; halted_proved = 0; corpus = 0
    for _ in range(600):
        nS, nK = rng.choice(shapes); s = rnd(rng, nS, nK, 0.08); corpus += 1
        h = halts_within(s); halters += h is not None
        for k in (1, 2, 3):
            d = backward.decide(s, k=k, max_patterns=30000, secs=3)
            if d['result'] == 'PROVED_NONHALT':
                if h is not None: halted_proved += 1
                if backward_check.check(s, d['cert'])[0]: found.append((s, k, d['cert']))
                else: bad_cert += 1
                break
    check('backward 2: %d random machines (%d halt within 1e5 steps): every certificate found (%d) is accepted by the checker' % (corpus, halters, len(found) + bad_cert), bad_cert == 0 and len(found) >= 60, 'bad %d, found %d' % (bad_cert, len(found)))
    check('backward 2: no machine that halts within 1e5 steps is proved', halted_proved == 0 and halters >= 50, '%d proved, %d halters' % (halted_proved, halters))
    # ---------------------------------------------------------------- 3
    bad = steps = machines = 0
    for _ in range(4000):
        nS, nK = rng.choice(shapes); s = rnd(rng, nS, nK, 0.25)
        h = halts_within(s, 400)
        if h is None or h < 5: continue
        k = rng.choice((2, 3)); keep = []
        d = backward.decide(s, k=k, max_patterns=40000, secs=3, stop_at_start=False, _keep=keep)
        if d['result'] == 'LIMIT': continue
        H = list(keep[0]); T = tm.parse(s) if (nS, nK) == (2, 6) else None
        _, _, Tm = backward.parse_machine(s)
        tape = {}; pos = 0; q = 0; machines += 1
        for t in range(h + 1):
            steps += 1
            if not any(matches(p, q, 0, tape, pos) for p in H if p[0] == q and p[2] == tape.get(pos, 0)): bad += 1
            r = Tm[(q, tape.get(pos, 0))]
            if r is None: break
            tape[pos] = r[0]; pos += r[1]; q = r[2]
        if machines >= 60: break
    check('backward 3: along the runs of %d halting machines (%d configurations) every configuration is matched by a pattern of the closure' % (machines, steps), bad == 0 and machines >= 40, 'unmatched %d' % bad)
    # ---------------------------------------------------------------- 4
    tried = accepted = 0
    for s, k, c in found:
        nq, nk, Tm = repwl3.parse_machine(s); rows_ = s.split('_')
        for _ in range(8):
            q = rng.randrange(nq); a = rng.randrange(nk); cell = rows_[q][3 * a:3 * a + 3]; row = list(rows_)
            new = rng.choice(['%d%s%s' % (rng.randrange(nk), rng.choice('LR'), rng.choice('ABCDEF'[:nq])) for _ in range(4)] + ['---'])
            if new == cell: continue
            row[q] = row[q][:3 * a] + new + row[q][3 * a + 3:]; m2 = '_'.join(row)
            if halts_within(m2) is None: continue
            tried += 1; accepted += backward_check.check(m2, c)[0]
        if tried >= 150: break
    check('backward 4: %d certificates transplanted onto mutants that halt are all rejected (%d accepted)' % (tried, accepted), accepted == 0 and tried >= 60, 'tried %d, accepted %d' % (tried, accepted))
    # ---------------------------------------------------------------- 5
    lost = tested = 0
    for s, k, c in found[:80]:
        for k2 in (k + 1, k + 2):
            d = backward.decide(s, k=k2, max_patterns=200000, secs=5)
            if d['result'] == 'LIMIT': continue
            tested += 1; lost += d['result'] != 'PROVED_NONHALT'
    check('backward 5: a machine proved at radius k is proved at k+1 and k+2 (%d checks, %d lost)' % (tested, lost), lost == 0 and tested >= 60, 'lost %d of %d' % (lost, tested))
    # ---------------------------------------------------------------- 6
    miss = n6 = 0
    for _ in range(300):
        nS, nK = rng.choice(shapes); s = rnd(rng, nS, nK, 0.1)
        h = halts_within(s, 3000)
        if h is None: continue
        for k in (1, 2, 3, 4):
            d = backward.decide(s, k=k, max_patterns=50000, secs=3)
            if d['result'] == 'LIMIT': continue
            n6 += 1; miss += d['result'] != 'HALT_REACHABLE_IN_ABSTRACTION'
    check('backward 6: halting machines always leave the start matched, at every radius (%d runs, %d exceptions)' % (n6, miss), miss == 0 and n6 >= 100, '%d exceptions of %d' % (miss, n6))


if __name__ == '__main__':
    res = []
    def check(name, cond, detail=''):
        res.append(cond); print('%s  %s %s' % ('PASS' if cond else 'FAIL', name, ('- ' + detail) if (detail and not cond) else ''))
    backward_tests(check)
    print('%d checks, %d failed' % (len(res), res.count(False)))
    sys.exit(1 if False in res else 0)
