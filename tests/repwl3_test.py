#!/usr/bin/env python3
"""Tests for the literature-form RepWL decider (tools/deciders/repwl3.py) and its independent checker (repwl3_check.py).  Imported by tests/run.py
(group repwl3_group) or run directly.

 1. EXTERNAL data: 140 BB(5) machines from the published RepWL parameter list (tests/data; block sizes up to 57): each is proved by our search with the
    published (block size, threshold) and the certificate is accepted by the checker
 2. spec agreement: the search's normal form / push / take / block simulation agree with the checker's own implementations on random inputs
    (including a block in which the machine provably never leaves)
 3. SOUNDNESS corpus: every certificate found is accepted by the checker; no machine that halts within 1e5 steps is proved
 4. SEMANTICS: along simulated runs of proved machines, at every block crossing the real configuration (state, side, head block, both half tapes) is matched
    by a listed config, by a regular-expression reading of the items (independent of the closure algebra); and every item exponent is respected
 5. TRANSPLANT: a certificate of a proved machine applied to a mutant that halts within 1e5 steps is rejected
 6. DIFFERENTIAL against the Python reproduction in bbchallenge-deciders (fetched on demand at a pinned commit; SKIP without network): wherever the
    reproduction proves a random 2-symbol machine, so do we with the same parameters; the converse is not required (we drop trailing blanks and tolerate
    blocks the machine never leaves)
"""
import os, sys, random, copy, json, re, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ('../tools', '../tools/deciders'):
    sys.path.insert(0, os.path.join(HERE, sub))
import tm, repwl3, repwl3_check
ROOT = tm.ROOT
LIT = {'url': 'https://github.com/bbchallenge/bbchallenge-deciders', 'commit': 'abcf5375c06b9706a3a8e4752c5fd834dd9c47af'}


def rnd(rng, nS=2, nK=6, pH=0.04):
    cells = []
    for q in range(nS):
        for a in range(nK):
            cells.append('---' if rng.random() < pH else str(rng.randrange(nK)) + rng.choice('LR') + rng.choice('ABCDEF'[:nS]))
    return '_'.join(''.join(cells[q * nK:(q + 1) * nK]) for q in range(nS))


def halts_within(s, n=100_000):
    nq, k, T = repwl3.parse_machine(s); tape = {}; pos = 0; q = 0
    for t in range(n):
        r = T[(q, tape.get(pos, 0))]
        if r is None: return t
        tape[pos] = r[0]; pos += r[1]; q = r[2]
    return None


def ensure_lit():
    """Directory of the pinned bbchallenge RepWL reproduction (fetched on demand), or (None, reason)."""
    d = os.path.join(ROOT, '.cache', 'ext', 'bbchallenge-deciders')
    sub = os.path.join(d, 'decider-repeated-word-list-reproduction')
    if os.path.exists(os.path.join(sub, 'decider.py')):
        return sub, ''
    try:
        os.makedirs(d, exist_ok=True)
        for cmd in (['git', 'init', '-q'], ['git', 'remote', 'add', 'origin', LIT['url']], ['git', 'fetch', '-q', '--depth', '1', 'origin', LIT['commit']], ['git', 'checkout', '-q', 'FETCH_HEAD']):
            r = subprocess.run(cmd, cwd=d, capture_output=True, text=True, timeout=300)
            if r.returncode and cmd[1] != 'remote': return None, 'could not fetch the reproduction: ' + r.stderr[:200]
    except Exception as e:
        return None, 'could not fetch the reproduction: %s' % e
    return (sub, '') if os.path.exists(os.path.join(sub, 'decider.py')) else (None, 'decider.py missing after fetch')


LIT_RUNNER = r'''
import sys, json, io, contextlib
sys.path.insert(0, '.')
sys.setrecursionlimit(100000)
from decider import deciderRep_WL
jobs = json.load(sys.stdin); out = []
for m, b, r, *cap in jobs:
    cap = cap[0] if cap else 20000
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            ok, exc, n, br = deciderRep_WL(m, b, r, cap, 5000, False, False)
        out.append(bool(ok))
    except Exception as e:
        out.append(None)
print(json.dumps(out))
'''


def lit_decide(sub, jobs):
    r = subprocess.run([sys.executable, '-c', LIT_RUNNER], cwd=sub, input=json.dumps(jobs), capture_output=True, text=True, timeout=1800)
    return json.loads(r.stdout.strip().split('\n')[-1])


# --------------------------------------------------------------------------- semantics helpers
def half_regex(H):
    """Regular expression over chr(1000 + block id) for a half read outward: items s^k / s^k s*, then blanks."""
    parts = []
    for s, k, p in H:
        c = re.escape(chr(1000 + s))
        parts.append('(?:%s){%d%s}' % (c, k, ',' if p else ''))
    return re.compile(''.join(parts) + '(?:%s)*' % re.escape(chr(1000)))


def semantics(string, cert, steps=4000):
    """Simulate; at every block crossing the real macro configuration must be matched by a listed config.  Returns (violations, crossings)."""
    nq, nk, T = repwl3_check.parse_machine(string)
    b = cert['b']; blocks = [tuple(x) for x in cert['blocks']]; bidx = {x: i for i, x in enumerate(blocks)}
    by = {}
    for qs, a, L, R in cert['configs']:
        by.setdefault((qs, a), []).append((half_regex([tuple(i) for i in L]), half_regex([tuple(i) for i in R])))
    tape = {}; pos = 0; q = 0; bad = crossings = 0
    def blk_at(x):
        return bidx.get(tuple(tape.get(x * b + i, 0) for i in range(b)))

    def check_here(e, j):
        nonlocal bad, crossings
        crossings += 1
        cells = list(tape) + [pos]
        jl, jh = min(cells) // b - 1, max(cells) // b + 1
        ids_l = [blk_at(x) for x in range(j - 1, jl - 1, -1)]
        ids_r = [blk_at(x) for x in range(j + 1, jh + 1)]
        a = blk_at(j)
        if a is None or None in ids_l or None in ids_r:
            bad += 1; return
        left = ''.join(chr(1000 + i) for i in ids_l); right = ''.join(chr(1000 + i) for i in ids_r)
        if not any(lr.fullmatch(left) and rr.fullmatch(right) for lr, rr in by.get((2 * q + e, a), [])):
            bad += 1
    check_here(0, 0)
    for _ in range(steps):
        r = T[(q, tape.get(pos, 0))]
        if r is None: return bad + 1000, crossings
        j0 = pos // b
        tape[pos] = r[0]; pos += r[1]; q = r[2]
        if pos // b != j0:
            check_here(0 if r[1] == 1 else 1, pos // b)
    return bad, crossings


def repwl3_tests(check):
    rng = random.Random(20261105)
    # ----------------------------------------------------------------- 1. external data
    rows = [l.split() for l in open(os.path.join(HERE, 'data', 'bbchallenge_repwl_params_sample.txt')) if l.strip()]
    proved = 0; ok = 0; bmax = 0
    for m, b, r in rows:
        d = repwl3.decide(m, b=int(b), T=int(r), max_configs=200_000, max_half=400, secs=120)
        if d['result'] == 'PROVED_NONHALT':
            proved += 1; ok += repwl3_check.check(m, d['cert'])[0]; bmax = max(bmax, int(b))
    check('repwl3 1: our search proves all %d published BB(5) machines with their published (block size up to %d, threshold) and the checker accepts every certificate' % (len(rows), bmax), proved == len(rows) and ok == proved, '%d proved, %d accepted' % (proved, ok))
    # ----------------------------------------------------------------- 2. spec agreement
    bad = 0; n = 0
    for _ in range(3000):
        Tk = rng.choice((2, 3, 4)); H = tuple((rng.choice((0, 1, 1, 2, 3)), rng.randrange(1, 6), rng.randrange(2)) for _ in range(rng.randrange(0, 7)))
        a = repwl3.normal(H, Tk); c = repwl3_check.normal(H, Tk); n += 1
        bad += a != c or repwl3_check.normal(c, Tk) != c
        w = rng.choice((0, 1, 2)); P = repwl3.push(a, w, Tk)
        bad += P != repwl3_check.normal(((w, 1, 0),) + a, Tk)
        bad += [(x, tuple(y)) for x, y in repwl3.take(a)] != [(x, tuple(y)) for x, y in repwl3_check.take(a)]
    check('repwl3 2: normal form, push and take of the search agree with the checker on %d random halves (and are idempotent)' % n, bad == 0, '%d disagreements' % bad)
    bad = 0; n = 0; loops = 0
    for _ in range(300):
        s = rnd(rng, rng.choice((2, 3)), rng.choice((2, 3, 6)), 0.06); b = rng.choice((1, 2, 3, 5))
        nq, nk, T = repwl3.parse_machine(s)
        M = repwl3.Blocks(T, b)
        for _ in range(8):
            qs = rng.randrange(2 * nq); blk = tuple(rng.randrange(nk) for _ in range(b))
            a = M.intern(blk); r1 = M.step(qs, a); r2 = repwl3_check.run_block(T, b, qs, blk); n += 1
            if r1 is None: bad += r2 != ('halt',)
            elif r1 == 'loop': bad += r2 != ('loop',); loops += 1
            elif r1 == 'timeout': bad += r2[0] != 'timeout'
            else: bad += not (r2[0] == 'exit' and M.table[r1[0]] == r2[1] and r1[1] == r2[2] and r1[2] == r2[3])
    check('repwl3 2: block simulation of the search and of the checker agree on %d random (machine, block) pairs (%d of them never leave the block)' % (n, loops), bad == 0 and loops >= 20, '%d disagreements, %d loops' % (bad, loops))
    loop_m = '0RB---_0LA---'
    d = repwl3.decide(loop_m, b=2, T=2)
    check('repwl3 2: a machine that cycles inside one block (b=2) is proved at once, as a dead end of the macro machine', d['result'] == 'PROVED_NONHALT' and repwl3_check.check(loop_m, d['cert'])[0])
    # ----------------------------------------------------------------- 3. soundness corpus
    corpus = [rnd(rng) for _ in range(150)] + [rnd(rng, 2, 3, 0.08) for _ in range(100)] + [rnd(rng, 3, 2, 0.08) for _ in range(100)] + [rnd(rng, 5, 2, 0.05) for _ in range(100)]
    found = []; halters = 0; bad_cert = 0; halted_proved = 0
    for s in corpus:
        h = halts_within(s); halters += h is not None
        for b, Tk in ((1, 2), (2, 2), (1, 3), (3, 3)):
            r = repwl3.decide(s, b=b, T=Tk, max_configs=5000, max_half=40, secs=5)
            if r['result'] == 'PROVED_NONHALT':
                if not repwl3_check.check(s, r['cert'])[0]: bad_cert += 1
                if h is not None: halted_proved += 1
                found.append((s, r['cert'])); break
    check('repwl3 3: %d random machines (%d halt within 1e5 steps): every certificate found (%d) is accepted by the checker' % (len(corpus), halters, len(found)), bad_cert == 0 and len(found) >= 150, 'bad %d, found %d' % (bad_cert, len(found)))
    check('repwl3 3: no machine that halts within 1e5 steps is proved', halted_proved == 0 and halters >= 10, '%d halters' % halters)
    # ----------------------------------------------------------------- 4. semantics
    big = sorted(found, key=lambda x: -len(x[1]['configs']))[:16]
    sb = sc = 0
    for s, c in big:
        v, k = semantics(s, c, 2500); sb += v; sc += k
    published = []
    for m, b, r in rows[:12]:
        d = repwl3.decide(m, b=int(b), T=int(r), max_configs=200_000, max_half=400, secs=60)
        published.append((m, d['cert']))
    pb = sum(semantics(m, c, 2000)[0] for m, c in published)
    check('repwl3 4: along simulated runs of %d proved machines (%d block crossings) every real configuration is matched by a listed config' % (len(big), sc), sb == 0 and sc > 500, '%d violations' % sb)
    check('repwl3 4: the same for 12 published BB(5) machines', pb == 0, '%d violations' % pb)
    # ----------------------------------------------------------------- 5. transplant
    tried = accepted = 0
    for s, c in found:
        if tried >= 60: break
        nq, nk, T = repwl3.parse_machine(s)
        for _ in range(12):
            q, a = rng.randrange(nq), rng.randrange(nk)
            row = s.split('_'); cell = row[q][3 * a:3 * a + 3]
            new = rng.choice(['%d%s%s' % (rng.randrange(nk), rng.choice('LR'), rng.choice('ABCDEF'[:nq])) for _ in range(4)] + ['---'])
            if new == cell: continue
            row[q] = row[q][:3 * a] + new + row[q][3 * a + 3:]; m2 = '_'.join(row)
            if halts_within(m2) is None: continue
            tried += 1; accepted += repwl3_check.check(m2, c)[0]
    check('repwl3 5: transplanting certificates onto %d halting mutants: none accepted' % tried, accepted == 0 and tried >= 30, 'tried %d, accepted %d' % (tried, accepted))
    # ----------------------------------------------------------------- 6. differential
    sub, why = ensure_lit()
    if sub is None:
        print('SKIP  repwl3 6: differential tests against the bbchallenge RepWL reproduction - %s' % why); return ['repwl3-lit']
    jobs = [[m, int(b), int(r)] for m, b, r in rows[20:50]]      # rows 0-19 are the largest block sizes, too slow for the reproduction's step-limited simulation
    lit = lit_decide(sub, jobs)
    check('repwl3 6: the bbchallenge reproduction proves the published machines with their parameters (%d of %d tried; timeouts count as not proved)' % (sum(1 for x in lit if x), len(jobs)), sum(1 for x in lit if x) >= 25, str(lit))
    rj = []
    for _ in range(60):
        rj.append([rnd(rng, 5, 2, 0.04), rng.choice((1, 2, 3, 4)), rng.choice((2, 3)), 1500])
    lit = lit_decide(sub, rj)
    lit_true = [j for j, x in zip(rj, lit) if x]
    mine = [repwl3.decide(m, b=b, T=r, max_configs=20000, max_half=200, secs=8)['result'] == 'PROVED_NONHALT' for m, b, r, _c in rj]
    miss = [j for j, x, y in zip(rj, lit, mine) if x and not y]
    extra = sum(1 for x, y in zip(lit, mine) if y and not x)
    check('repwl3 6: on %d random 5-state 2-symbol machines x (b, T) the reproduction proves %d; we prove all of them (we prove %d more)' % (len(rj), len(lit_true), extra), not miss and len(lit_true) >= 5, 'missed %s' % miss[:3])
    return []


if __name__ == '__main__':
    res = []
    def check(name, cond, detail=''):
        res.append(bool(cond)); print('%s  %s %s' % ('PASS' if cond else 'FAIL', name, ('- ' + detail) if (detail and not cond) else '')); sys.stdout.flush()
    repwl3_tests(check)
    print('\n%d checks, %d failed' % (len(res), res.count(False)))
    sys.exit(1 if False in res else 0)
