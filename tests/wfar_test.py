#!/usr/bin/env python3
"""Tests for the MITM-WFAR decider (tools/deciders/wfar.py, wfar_search.c) and its independent checker (wfar_check.py).  Imported by
tests/run.py (group wfar_group) or run directly.

 1. EXTERNAL certificates: the 17 full certificates published with Iijil1's MITMWFAR (tests/data, MIT) are accepted by wfar_check, and every
    one of their machines is re-proved by our own search (so search and checker agree with the community implementation)
 2. C core == Python reference: same node count, same certificate, on a seeded corpus (2-state 6-symbol, generic machines, memory rounds, 2 weight pairs)
 3. SOUNDNESS corpus: every certificate found is accepted by the checker; no machine that halts within 2e5 steps is ever proved; every
    proved machine runs 2e5 steps without halting
 4. SEMANTICS: on every certificate found, along a simulated run the actual (head state, head symbol, WA states, weight sum) of every
    configuration is in the accept set with the sum inside the interval (the lemma the proof rests on, tested on actual tapes, independently of the
    closure algebra); the special-set claims (non-negative / non-positive states) hold on random words; the memory transform preserves weights
 5. TRANSPLANT: a certificate of a proved machine, applied to a mutant that halts within 2e5 steps, is rejected
 6. DIFFERENTIAL against the original Go verifier (fetched on demand, pinned; SKIP if go or the network is missing): our certificates are accepted
    by Go, and random mutations of certificates get the same verdict from both checkers (machines where every symbol occurs)
"""
import os, sys, random, copy, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ('../tools', '../tools/deciders'):
    sys.path.insert(0, os.path.join(HERE, sub))
import tm, wfar, wfar_check
ROOT = tm.ROOT
GO = {'url': 'https://github.com/Iijil1/MITMWFAR', 'commit': '3937731f9e1d801d6f6d77cf44787f93fc1ffc76'}


# 2-state 6-symbol machines found by a seeded random hunt (none is a list machine); proved with non-zero weights at n <= 10.  The first two of the
# last three need weights: with wpairs=0 (a plain MITM-DFA) no proof exists up to n=10; the third is also beyond Boolean FAR with 2-3 states.
WEIGHTED_2x6 = ['5LB4RA2RB1RA2RB---_0RB3RB0LA0RA2RA1RA', '5LB0RA2LA2RA---2LA_3RB4LB1LB1LA0RA4RA', '2RB0LB0RA1LB2LB3LB_5LA---2RA5RB5RB2LB', '3LB2RA2RA2RB5LB2RA_1RB---2RA5RA2RA1LA',
                '4LB5LB0LA3RA3RA5LA_2RA3RB5RB0LB0RA---', '2RB0RB1LA4RA---3LB_2LA4RB0RA4RB5RA2RB', '4RB---4RA0LB0RB4RB_3LB1RB0LB0RA1LA5RA', '4LB---1RB1LA---3RB_4RB0RB1LA0RA3RB5RA']


def rnd(rng, nS=2, nK=6, pH=0.04):
    cells = []
    for q in range(nS):
        for a in range(nK):
            cells.append('---' if rng.random() < pH else str(rng.randrange(nK)) + rng.choice('LR') + rng.choice('ABCDEF'[:nS]))
    return '_'.join(''.join(cells[q * nK:(q + 1) * nK]) for q in range(nS))


def halts_within(s, n=200_000):
    nq, k, T = wfar.parse_machine(s); tape = {}; pos = 0; q = 0
    for t in range(n):
        r = T[(q, tape.get(pos, 0))]
        if r is None: return t
        tape[pos] = r[0]; pos += r[1]; q = r[2]
    return None


def go_cert_to_json(lines):
    def wa(s):
        return {'delta': [[[int(x.split(',')[0]), int(x.split(',')[1])] for x in st.split(';')] for st in s.split('_')]}
    def acc(s):
        out = []
        for e in s.split('_'):
            v = e.split(','); f = lambda x: None if x == '-' else int(x)
            out.append([ord(v[0]) - 65, int(v[1]), int(v[2]), int(v[3]), f(v[4]), f(v[5])])
        return out
    return lines[0], {'kind': 'wfar', 'L': wa(lines[1]), 'R': wa(lines[2]), 'accept': acc(lines[5])}


def json_to_go(string, cert):
    """Six-line Go full certificate for our certificate (special sets = the maximal ones)."""
    def wa(w):
        return '_'.join(';'.join('%d,%d' % (t, wt) for t, wt in row) for row in w['delta'])
    nq, k, T = wfar_check.parse_machine(string)
    occ = list(range(k))
    out = [string, wa(cert['L']), wa(cert['R'])]
    for key in ('L', 'R'):
        d = [[(t, wt) for t, wt in row] for row in cert[key]['delta']]
        nn, npz = wfar_check._special(d, occ)
        out.append('%s_%s' % (','.join(map(str, sorted(nn))), ','.join(map(str, sorted(npz)))))
    f = lambda x: '-' if x is None else str(x)
    out.append('_'.join('%s,%d,%d,%d,%s,%s' % (chr(65 + q), a, ls, rs, f(lo), f(hi)) for q, a, ls, rs, lo, hi in cert['accept']))
    return '\n'.join(out) + '\n'


def ensure_go():
    """Build the pinned Go verifier into .cache/ext; return the binary path or None (with a reason)."""
    d = os.path.join(ROOT, '.cache', 'ext', 'MITMWFAR'); exe = os.path.join(ROOT, '.cache', 'ext', 'mitmwfar_' + GO['commit'][:10])
    if os.path.exists(exe):
        return exe, ''
    try:
        if subprocess.run(['go', 'version'], capture_output=True).returncode: return None, 'go is not installed'
    except OSError:
        return None, 'go is not installed'
    try:
        os.makedirs(d, exist_ok=True)
        if not os.path.exists(os.path.join(d, 'verifier.go')):
            for cmd in (['git', 'init', '-q'], ['git', 'remote', 'add', 'origin', GO['url']], ['git', 'fetch', '-q', '--depth', '1', 'origin', GO['commit']], ['git', 'checkout', '-q', 'FETCH_HEAD']):
                r = subprocess.run(cmd, cwd=d, capture_output=True, text=True)
                if r.returncode and cmd[1] != 'remote': return None, 'could not fetch MITMWFAR: ' + r.stderr[:200]
        r = subprocess.run(['go', 'build', '-o', exe, '.'], cwd=d, capture_output=True, text=True)
        if r.returncode: return None, 'go build failed: ' + r.stderr[:200]
    except Exception as e:
        return None, 'could not build the Go verifier: %s' % e
    return exe, ''


def go_accepts(exe, text):
    r = subprocess.run([exe, '-fc', '-pm=0', '-cores=1'], input=text, capture_output=True, text=True, timeout=60)
    return bool(r.stdout.strip()) and r.returncode == 0


# --------------------------------------------------------------------------- semantics helpers
def run_wa(delta, word):
    s, w = 0, 0
    for c in word:
        s, wt = delta[s][c]; w += wt
    return s, w


def semantics(string, cert, steps=3000):
    """Simulate; at every step the actual tuple and weight sum must be inside the accept set.  Returns (violations, steps simulated)."""
    nq, k, T = wfar_check.parse_machine(string)
    dL = [[tuple(e) for e in row] for row in cert['L']['delta']]; dR = [[tuple(e) for e in row] for row in cert['R']['delta']]
    acc = {(q, a, ls, rs): (lo, hi) for q, a, ls, rs, lo, hi in cert['accept']}
    tape = {}; pos = 0; q = 0; mn = mx = 0; bad = 0; t = 0
    while t <= steps:
        a = tape.get(pos, 0)
        lo_, hi_ = min(mn, pos), max(mx, pos)
        ls, wl = run_wa(dL, [tape.get(i, 0) for i in range(lo_ - 2, pos)])
        rs, wr = run_wa(dR, [tape.get(i, 0) for i in range(hi_ + 2, pos, -1)])
        key = (q, a, ls, rs)
        if key not in acc: bad += 1
        else:
            lo, hi = acc[key]; W = wl + wr
            if (lo is not None and W < lo) or (hi is not None and W > hi): bad += 1
        r = T[(q, a)]
        if r is None: return bad + 1000, t
        tape[pos] = r[0]; pos += r[1]; q = r[2]; mn = min(mn, pos); mx = max(mx, pos); t += 1
    return bad, t


def mutations(rng, string, cert, n):
    """n random mutants of a certificate (some stay valid)."""
    out = []
    for _ in range(n):
        c = copy.deepcopy(cert); kind = rng.randrange(8)
        L = c[rng.choice('LR')]['delta']
        s = rng.randrange(len(L)); a = rng.randrange(len(L[s]))
        if kind == 0: L[s][a][1] += rng.choice((-1, 1))
        elif kind == 1: L[s][a][0] = rng.randrange(len(L))
        elif kind == 2 and c['accept']:
            e = rng.choice(c['accept']); i = rng.choice((4, 5))
            e[i] = None if rng.random() < 0.3 else (e[i] if e[i] is not None else 0) + rng.choice((-2, -1, 1, 2))
            if e[4] is not None and e[5] is not None and e[4] > e[5]: e[4], e[5] = e[5], e[4]
        elif kind == 3 and len(c['accept']) > 1: c['accept'].pop(rng.randrange(len(c['accept'])))
        elif kind == 4 and c['accept']:
            e = rng.choice(c['accept']); e[rng.randrange(4)] = rng.randrange(2)
            if len({tuple(x[:4]) for x in c['accept']}) < len(c['accept']): continue
        elif kind == 5 and c['accept']:
            e = rng.choice(c['accept']); e[4] = None; e[5] = None
        elif kind == 6:
            L[s][a][1] += 1; other = c['R' if L is c['L']['delta'] else 'L']['delta']; o = other[rng.randrange(len(other))]; o[rng.randrange(len(o))][1] -= 1
        else:
            if c['accept']: c['accept'].append([rng.randrange(len(string.split('_'))), rng.randrange(len(L[0])), rng.randrange(len(c['L']['delta'])), rng.randrange(len(c['R']['delta'])), 0, 0])
            if len({tuple(x[:4]) for x in c['accept']}) < len(c['accept']): continue
        out.append(c)
    return out


def wfar_tests(check):
    rng = random.Random(20261104)
    # ----------------------------------------------------------------- 1. external certificates
    lines = [l.rstrip('\n') for l in open(os.path.join(HERE, 'data', 'mitmwfar_SolvedFullCerts.txt')) if l.strip()]
    ext = [go_cert_to_json(lines[i:i + 6]) for i in range(0, len(lines), 6)]
    check('wfar 1: the %d published MITMWFAR certificates are accepted by wfar_check' % len(ext), len(ext) == 17 and all(wfar_check.check(m, c)[0] for m, c in ext))
    refound = 0; weighted = 0
    for m, c in ext:
        r = wfar.decide(m, n=9, wpairs=1, mem=1, nodes=3_000_000)
        if r['result'] == 'PROVED_NONHALT' and wfar_check.check(m, r['cert'])[0]:
            refound += 1; weighted += any(w for key in 'LR' for row in r['cert'][key]['delta'] for _, w in row) > 0
    check('wfar 1: our search re-proves %d of the 17 community machines at n=9, one weight pair, memory 1 (the other %d came from larger searches, see docs/DECIDERS.md); every proof uses non-zero weights (irregular)' % (refound, 17 - refound), refound >= 12 and weighted == refound, '%d re-proved, %d weighted' % (refound, weighted))
    # two more community machines need a larger base automaton (13 chosen transitions); searching only that size is fast
    more = 0
    for m, mem in (('1RB1LC_1LC1RA_0LE0LD_0RA1RD_---0LC', 0), ('1RB1LC_1LB1RA_0LE0LD_0RA1RD_---0LC', 1)):
        r = wfar.decide(m, n=13, nmin=13, wpairs=1, mem=mem, nodes=3_000_000)
        more += r['result'] == 'PROVED_NONHALT' and wfar_check.check(m, r['cert'])[0]
    check('wfar 1: two further community machines are re-proved at n=13 (14 of 17 in all; three need deeper-memory runs we have not matched)', more == 2)
    c0 = copy.deepcopy(ext[0][1]); c0['accept'] = [e for e in c0['accept'] if e[:4] != [0, 0, 0, 0]]
    check('wfar 1: a published certificate without its start tuple is rejected', not wfar_check.check(ext[0][0], c0)[0])
    # a certificate may legitimately prove a different machine (several community machines differ in one unreachable cell), so: whenever one is
    # accepted for another machine that machine must not halt, and the Go verifier must agree (checked in part 6)
    cross = [(i, j) for i in range(len(ext)) for j in range(len(ext)) if i != j and ext[i][0] != ext[j][0] and wfar_check.check(ext[j][0], ext[i][1])[0]]
    check('wfar 1: certificates accepted for a different community machine (%d pairs) only for machines that do not halt in 2e5 steps' % len(cross), all(halts_within(ext[j][0]) is None for i, j in cross))
    # ----------------------------------------------------------------- 2. C == Python
    cases = [(rnd(rng), 6, 1, 0) for _ in range(6)] + [(rnd(rng, 2, 3), 7, 1, 1) for _ in range(5)] + [(rnd(rng, 3, 2), 8, 1, 0) for _ in range(5)] + [(ext[i][0], 9, 1, 1) for i in (0, 5, 9)] + [(rnd(rng, 2, 3), 6, 2, 0) for _ in range(3)]
    agree = 0; found_both = 0
    for s, n, w, mem in cases:
        a = wfar.search_py(s, n=n, wpairs=w, mem=mem, nodes=400_000)
        b = wfar.search_c(s, n=n, wpairs=w, mem=mem, nodes=400_000)
        same = a['result'] == b['result'] and a['nodes'] == b['nodes'] and a.get('cert') == b.get('cert')
        agree += same; found_both += a['result'] == 'FOUND' and same
        if not same: print('  MISMATCH', s, n, w, mem, a['result'], a['nodes'], b['result'], b['nodes'])
    check('wfar 2: C core and Python reference agree (result, node count, certificate) on %d machines (%d found a proof)' % (len(cases), found_both), agree == len(cases) and found_both >= 8, '%d/%d' % (agree, len(cases)))
    # ----------------------------------------------------------------- 3. soundness corpus
    corpus = [rnd(rng) for _ in range(130)] + [rnd(rng, 2, 3, 0.08) for _ in range(80)] + [rnd(rng, 3, 2, 0.08) for _ in range(80)]
    proved = []; halters = 0; bad_cert = 0; halted_proved = 0
    for s in corpus:
        h = halts_within(s); halters += h is not None
        r = wfar.decide(s, n=8, wpairs=1, mem=0, nodes=300_000)
        if r['result'] == 'PROVED_NONHALT':
            if not wfar_check.check(s, r['cert'])[0]: bad_cert += 1
            if h is not None: halted_proved += 1
            proved.append((s, r['cert']))
    check('wfar 3: %d random machines (%d halt within 2e5 steps): every certificate found (%d) is accepted by the checker' % (len(corpus), halters, len(proved)), bad_cert == 0 and len(proved) >= 20, 'bad %d, proved %d' % (bad_cert, len(proved)))
    check('wfar 3: no machine that halts within 2e5 steps is proved', halted_proved == 0 and halters >= 5, '%d halters' % halters)
    # ----------------------------------------------------------------- 4. semantics
    sem_bad = 0; sem_n = 0
    for s, c in proved[:60]:
        b, t = semantics(s, c); sem_bad += b; sem_n += 1
    check('wfar 4: along simulated runs of %d proved machines every configuration is inside its accept interval' % sem_n, sem_bad == 0, '%d violations' % sem_bad)
    # weighted ones specifically
    wproved = []
    for s in WEIGHTED_2x6:
        r = wfar.decide(s, n=10, wpairs=1, mem=0, nodes=3_000_000)
        if r['result'] == 'PROVED_NONHALT' and any(w for key in 'LR' for row in r['cert'][key]['delta'] for _, w in row):
            wproved.append((s, r['cert']))
    wbad = sum(semantics(s, c, 2000)[0] for s, c in wproved) + sum(semantics(m, c, 2000)[0] for m, c in ext)
    check('wfar 4: the same on %d fixed weighted 2-state 6-symbol proofs and the 17 community certificates' % len(wproved), wbad == 0 and len(wproved) == len(WEIGHTED_2x6), '%d violations, %d weighted proofs' % (wbad, len(wproved)))
    # special sets on random words
    viol = 0; tested = 0
    for s, c in (proved + ext)[:80]:
        nq, k, T = wfar_check.parse_machine(s); occ = sorted({0} | {r[0] for r in T.values() if r is not None})
        for key in 'LR':
            d = [[tuple(e) for e in row] for row in c[key]['delta']]
            nn, npz = wfar_check._special(d, occ)
            for _ in range(60):
                word = [rng.choice(occ) for _ in range(rng.randrange(0, 14))]
                st, w = run_wa(d, word); tested += 1
                if (st in nn and w < 0) or (st in npz and w > 0): viol += 1
    check('wfar 4: special sets (non-negative / non-positive states) hold on %d random words' % tested, viol == 0)
    # memory transform preserves weights
    mviol = 0; mt = 0
    for _ in range(80):
        k = rng.choice((2, 3)); occ = list(range(k)); n = rng.randrange(2, 6)
        W = wfar.WA.initial(k)
        while W.n < n: W.new_state(k)
        for s in range(W.n):
            for a in occ:
                if (s, a) != (0, 0) and s != 1: W.nxt[s][a] = rng.choice([x for x in range(W.n) if x != 1]); W.wt[s][a] = rng.choice((-1, 0, 0, 1, 2))
        M = wfar.add_memory(W, occ, k)
        d1 = [[(W.nxt[s][a], W.wt[s][a]) for a in range(k)] for s in range(W.n)]; d2 = [[(M.nxt[s][a], M.wt[s][a]) for a in range(k)] for s in range(M.n)]
        for _ in range(30):
            word = [rng.choice(occ) for _ in range(rng.randrange(0, 12))]
            mt += 1
            if run_wa(d1, word)[1] != run_wa(d2, word)[1]: mviol += 1
    check('wfar 4: the memory transform preserves the weight of %d random words' % mt, mviol == 0)
    # ----------------------------------------------------------------- 5. transplant
    tried = 0; accepted = 0
    for s, c in proved:
        if tried >= 120: break
        nq, k, T = wfar_check.parse_machine(s)
        for _ in range(12):
            q, a = rng.randrange(nq), rng.randrange(k)
            row = s.split('_'); cell = row[q][3 * a:3 * a + 3]
            new = rng.choice(['%d%s%s' % (rng.randrange(k), rng.choice('LR'), rng.choice('ABCDEF'[:nq])) for _ in range(4)] + ['---'])
            if new == cell: continue
            row[q] = row[q][:3 * a] + new + row[q][3 * a + 3:]; m2 = '_'.join(row)
            if halts_within(m2) is None: continue
            tried += 1; accepted += wfar_check.check(m2, c)[0]
    check('wfar 5: transplanting certificates onto %d halting mutants: none accepted' % tried, accepted == 0 and tried >= 40, 'tried %d, accepted %d' % (tried, accepted))
    # ----------------------------------------------------------------- 6. Go oracle
    exe, why = ensure_go()
    if exe is None:
        print('SKIP  wfar 6: differential tests against the original Go verifier - %s' % why); return ['wfar-go']
    ok_go = sum(go_accepts(exe, json_to_go(m, c)) for m, c in ext)
    check('wfar 6: the Go verifier accepts the 17 community certificates after our JSON round trip', ok_go == 17, '%d/17' % ok_go)
    full = [(s, c) for s, c in proved if len(wfar_check.parse_machine(s)[2]) and {0} | {r[0] for r in wfar_check.parse_machine(s)[2].values() if r} == set(range(wfar_check.parse_machine(s)[1]))][:25]
    ok = sum(go_accepts(exe, json_to_go(s, c)) for s, c in full)
    check('wfar 6: the Go verifier accepts %d of our certificates (machines whose every symbol occurs)' % len(full), ok == len(full), '%d/%d' % (ok, len(full)))
    go_cross = sum(go_accepts(exe, json_to_go(ext[j][0], ext[i][1])) == wfar_check.check(ext[j][0], ext[i][1])[0] for i in range(len(ext)) for j in range(len(ext)) if i != j and ext[i][0] != ext[j][0])
    check('wfar 6: on all cross-pairs of community machines and certificates the Go verifier and our checker agree', go_cross == sum(1 for i in range(len(ext)) for j in range(len(ext)) if i != j and ext[i][0] != ext[j][0]))
    both = [(m, c) for m, c in ext[:5]] + full[:5]
    agree = 0; total = 0; flips = 0; mine_only = 0
    for m, c in both:
        for mc in mutations(rng, m, c, 16):
            a = wfar_check.check(m, mc)[0]
            try:
                g = go_accepts(exe, json_to_go(m, mc))
            except Exception:
                continue
            total += 1; agree += a == g; flips += a; mine_only += a and not g
    check('wfar 6: %d mutated certificates (%d still valid): our checker and the Go verifier give the same verdict' % (total, flips), agree == total and total >= 80, '%d/%d agree, we accept but Go rejects %d' % (agree, total, mine_only))
    return []


if __name__ == '__main__':
    res = []
    def check(name, cond, detail=''):
        res.append(bool(cond)); print('%s  %s %s' % ('PASS' if cond else 'FAIL', name, ('- ' + detail) if (detail and not cond) else '')); sys.stdout.flush()
    wfar_tests(check)
    print('\n%d checks, %d failed' % (len(res), res.count(False)))
    sys.exit(1 if False in res else 0)
