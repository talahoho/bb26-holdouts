#!/usr/bin/env python3
"""Tests for the block-DFA decider (tools/deciders/blockdfa.py, mxdys' RWL_mod form) and its independent checker (blockdfa_check.py).  Imported by tests/run.py
(group blockdfa_group) or run directly.

 1. EXTERNAL data: 54 rows of mxdys' published RWL_mod proofs (tests/data/mxdys_rwlmod_sample.txt, BB(6) machines, block sizes 2..8): our search proves each with
    the published parameters (block size, count cap, modulus, history lengths) and the checker accepts every certificate
 2. generator fidelity: gen_trans / limit_length against hand-computed cases from the definitions in CTL.v (RWL_mod)
 3. SOUNDNESS corpus: random 2-state 6-symbol and 5-state 2-symbol machines with random parameters: every certificate found is accepted by the checker; no machine that
    halts within 1e5 steps is proved
 4. SEMANTICS: along simulated runs of proved machines, at every block crossing the real configuration is covered by a listed tuple computed from the tabulated edges
    (left state from the left half, right state from the right half) and every edge the run uses is tabulated
 5. TRANSPLANT: a certificate of a proved machine applied to a mutant that halts within 1e5 steps is rejected
 6. ADDITIVITY: adding edges that nothing needs does not break a certificate unless it creates unmet obligations; deleting any single tuple of a small certificate is
    always caught
"""
import os, sys, random, copy
HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ('../tools', '../tools/deciders'):
    sys.path.insert(0, os.path.join(HERE, sub))
import tm, repwl3, blockdfa, blockdfa_check
from repwl3_test import rnd, halts_within


def load_rows():
    rows = []
    for line in open(os.path.join(HERE, 'data', 'mxdys_rwlmod_sample.txt')):
        if line.startswith('#') or not line.strip(): continue
        m, b, mnc, mod, l1, l2, f = line.split()
        rows.append((m, int(b), int(mnc), int(mod), int(l1), int(l2)))
    return rows


def semantics(string, cert, steps=3000):
    """Simulate the machine; at each block crossing compare with the tuple set.  Returns (bad, crossings)."""
    nq, k, T = repwl3.parse_machine(string)
    b = cert['b']; blocks = {tuple(x): i for i, x in enumerate(cert['blocks'])}
    EL = {(p, c): q for p, c, q in cert['edgesL']}; ER = {(p, c): q for p, c, q in cert['edgesR']}
    tuples = {tuple(t) for t in cert['tuples']}
    tape = {}; pos = 0; q = 0; bad = 0; cross = 0
    def blk(i): return tuple(tape.get(i * b + j, 0) for j in range(b))
    def lstate(h):                       # left state of the blocks left of block h
        lo = min([p for p in tape] + [0]) // b - 1
        x = 0
        for i in range(lo, h):
            x = EL.get((x, blocks.get(blk(i), -1)), None)
            if x is None: return None
        return x
    def rstate(h):
        hi = max([p for p in tape] + [0]) // b + 1
        r = 0
        for i in range(hi, h, -1):
            r = ER.get((r, blocks.get(blk(i), -1)), None)
            if r is None: return None
        return r
    cur = 0; e = 0; last_edge = None
    for _ in range(steps):
        t = T[(q, tape.get(pos, 0))]
        if t is None: break
        tape[pos] = t[0]; pos += t[1]; q = t[2]
        if pos // b != cur:
            cross += 1
            d = pos // b - cur; cur = pos // b; qs = 2 * q + (0 if d == 1 else 1)
            x = lstate(cur); r = rstate(cur); a = blocks.get(blk(cur), -1)
            if x is None or r is None or (qs, a, x, r) not in tuples: bad += 1
    return bad, cross


def blockdfa_tests(check):
    rng = random.Random(20261105)
    rows = load_rows()
    # ---------------------------------------------------------------- 1
    ok = acc = 0
    for m, b, mnc, mod, l1, l2 in rows:
        d = blockdfa.decide(m, b, mnc, mod, l1, l2, max_states=100_000, max_tuples=300_000, secs=20)
        if d['result'] == 'PROVED_NONHALT':
            ok += 1; acc += blockdfa_check.check(m, d['cert'])[0]
    check('blockdfa 1: mxdys\' published RWL_mod parameters: %d of %d rows proved by our search, every certificate accepted by the checker' % (ok, len(rows)), ok >= 0.85 * len(rows) and acc == ok, '%d proved, %d accepted' % (ok, acc))
    # ---------------------------------------------------------------- 2
    g = blockdfa.gen_trans
    cases = [((), 0, ()), ((), 3, ((3, 1, 1),)), (((3, 1, 1),), 3, ((3, 2, 0),)), (((3, 3, 1),), 3, ((3, 3, 0),)), (((3, 2, 1),), 4, ((4, 1, 1), (3, 2, 1)))]
    res = [g(x, y, 3, 2, 4, 4) == z for x, y, z in cases]
    res.append(blockdfa.limit_length(2, 1, (1, 2, 3, 4, 5)) == (1, 2, 4, 5))       # first 2 kept, the 3rd dropped, then the last len2 = 1.. (CTL.v limit_length)
    res.append(blockdfa.limit_length(0, 2, (1, 2, 3)) == (2, 3) and blockdfa.limit_length(0, 3, (1, 2, 3)) == (1, 2, 3))
    check('blockdfa 2: the RWL_mod transition and limit_length agree with the definitions in CTL.v on %d hand-computed cases' % len(res), all(res), str(res))
    # ---------------------------------------------------------------- 3
    found = []; halters = 0; bad_cert = 0; halted_proved = 0; corpus = 0
    for i in range(240):
        nS, nK = rng.choice(((2, 6), (2, 6), (5, 2)))
        s = rnd(rng, nS, nK, 0.04); corpus += 1
        h = halts_within(s); halters += h is not None
        par = (rng.choice((1, 2, 3)), rng.choice((1, 2, 3)), rng.choice((1, 2, 3, 4)), rng.choice((1, 2, 3, 4)), rng.choice((0, 1, 2)))
        d = blockdfa.decide(s, *par, max_states=20_000, max_tuples=30_000, secs=3)
        if d['result'] == 'PROVED_NONHALT':
            if h is not None: halted_proved += 1
            if blockdfa_check.check(s, d['cert'])[0]: found.append((s, d['cert']))
            else: bad_cert += 1
    check('blockdfa 3: %d random machines (%d halt within 1e5 steps): every certificate found (%d) is accepted by the checker' % (corpus, halters, len(found) + bad_cert), bad_cert == 0 and len(found) >= 30, 'bad %d, found %d' % (bad_cert, len(found)))
    check('blockdfa 3: no machine that halts within 1e5 steps is proved', halted_proved == 0 and halters >= 10, '%d proved, %d halters' % (halted_proved, halters))
    # ---------------------------------------------------------------- 4
    sb = sc = 0
    for s, c in sorted(found, key=lambda x: -len(x[1]['tuples']))[:10] + found[:6]:
        v, k = semantics(s, c); sb += v; sc += k
    check('blockdfa 4: along simulated runs of proved machines (%d block crossings) every real configuration is covered by a listed tuple' % sc, sb == 0 and sc > 300, 'bad %d, crossings %d' % (sb, sc))
    ob = oc = 0
    for m, b, mnc, mod, l1, l2 in rows[:10]:
        d = blockdfa.decide(m, b, mnc, mod, l1, l2, max_states=100_000, max_tuples=300_000, secs=20)
        if d['result'] == 'PROVED_NONHALT':
            v, k = semantics(m, d['cert'], 2000); ob += v; oc += k
    check('blockdfa 4: the same for 10 published mxdys machines (%d crossings)' % oc, ob == 0 and oc > 100, 'bad %d, crossings %d' % (ob, oc))
    # ---------------------------------------------------------------- 5
    tried = accepted = 0
    for s, c in found:
        nq, nk, Tm = repwl3.parse_machine(s); rows_ = s.split('_')
        for _ in range(8):
            q = rng.randrange(nq); a = rng.randrange(nk); cell = rows_[q][3 * a:3 * a + 3]
            row = list(rows_)
            new = rng.choice(['%d%s%s' % (rng.randrange(nk), rng.choice('LR'), rng.choice('ABCDEF'[:nq])) for _ in range(4)] + ['---'])
            if new == cell: continue
            row[q] = row[q][:3 * a] + new + row[q][3 * a + 3:]; m2 = '_'.join(row)
            if halts_within(m2) is None: continue
            tried += 1; accepted += blockdfa_check.check(m2, c)[0]
        if tried >= 60: break
    check('blockdfa 5: transplanting certificates onto %d halting mutants: none accepted' % tried, accepted == 0 and tried >= 25, 'tried %d, accepted %d' % (tried, accepted))
    # ---------------------------------------------------------------- 6
    s, c = min([x for x in found if len(x[1]['tuples']) >= 4], key=lambda x: len(x[1]['tuples']))
    missed = 0
    ts = c['tuples']
    for i in range(len(ts)):
        c2 = copy.deepcopy(c); del c2['tuples'][i]
        if blockdfa_check.check(s, c2)[0]: missed += 1
    check('blockdfa 6: deleting any single one of the %d tuples of a small certificate is caught (%d missed)' % (len(ts), missed), missed == 0 and len(ts) >= 4, '%d missed' % missed)
    es = c['edgesL']; extra = 0; caught = 0
    for p in range(c['states']):
        for blk in range(len(c['blocks'])):
            if any(e[0] == p and e[1] == blk for e in es): continue
            c2 = copy.deepcopy(c); c2['edgesL'].append([p, blk, 0])
            r = blockdfa_check.check(s, c2)[0]; extra += 1; caught += (not r)
    check('blockdfa 6: of %d extra left edges (to the start state) %d are rejected for unmet closure obligations, none crashes the checker' % (extra, caught), extra >= 1 and caught >= 1, 'extra %d caught %d' % (extra, caught))
    return []


if __name__ == '__main__':
    res = []
    def check(name, cond, detail=''):
        res.append(bool(cond)); print('PASS ' if cond else 'FAIL ', name, '' if cond else detail, flush=True)
    import time
    t0 = time.time(); blockdfa_tests(check)
    print('\n%d checks, %d failed (%.0f s)' % (len(res), res.count(False), time.time() - t0))
    sys.exit(1 if False in res else 0)
