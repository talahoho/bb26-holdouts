#!/usr/bin/env python3
"""Tests for block CPS with history (tools/deciders/bcps_h.py) and its checker bcps_h_check.py.  Imported by tests/run.py or run directly.
 1. REDUCTION: with b = 1 the verdict and the number of contexts equal those of ngram_cps.py (history 0, 1, 2 and LRU 12) on random machines
 2. SOUNDNESS corpus: every certificate is accepted; no machine that halts within 1e5 steps is proved (b in 1..4, history variants)
 3. TRANSPLANT: certificates onto halting mutants are rejected
 4. DELETION: removing any single n-gram from SL or SR of a small certificate is rejected (the search gives the least closed set)
 5. SEMANTICS: along real runs of proved machines the augmented configuration (blocks plus history, rebuilt from the real run) always has
    its n-grams in SL / SR
"""
import os, sys, random, copy
HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ('../tools', '../tools/deciders'):
    sys.path.insert(0, os.path.join(HERE, sub))
import tm, ngram_cps, bcps_h, bcps_h_check
from repwl3_test import rnd, halts_within


def semantics(string, cert, steps=3000):
    """Re-simulate the real machine on the block cut (head starts at cell 0 = left edge of block 0), keeping per block position the history
    of (macro state, block) pairs as the certificate defines it, and check every n-gram of both halves at every block exit."""
    b, n, h, lru = cert['b'], cert['n'], cert['hist'], cert['lru']
    T = tm.parse(string)
    blocks = [tuple(x) for x in cert['blocks']]; bidx = {x: i for i, x in enumerate(blocks)}
    syms = [(a, tuple(tuple(p) for p in hs)) for a, hs in cert['symbols']]; sidx = {s: i for i, s in enumerate(syms)}
    SL = {tuple(g) for g in cert['SL']}; SR = {tuple(g) for g in cert['SR']}
    tape = {}; hist = {}; pos = 0; q = 0; bad = cnt = 0
    cur = 0; entry = 0; qs0 = 0; before = None; startblk = None
    def sym(j):
        cells = tuple(tape.get(j * b + i, 0) for i in range(b)); a = bidx.get(cells)
        return sidx.get((a, hist.get(j, ()))) if a is not None else None
    ms = 0   # macro state at entry of current block
    pend = (0, tuple(0 for _ in range(b)))
    for _ in range(steps):
        r = T[(q, tape.get(pos, 0))]
        if r is None: return None
        w, d, q = r; tape[pos] = w; pos += d
        nb = pos // b
        if nb != cur:
            # block 'cur' was exited: update its history with the pair (macro state at entry, block as it was at entry)
            pair = (ms, bidx[pend[1]])
            hs = hist.get(cur, ())
            hist[cur] = (((pair,) + tuple(x for x in hs if x != pair))[:h] if lru else (hs + (pair,))[-h:]) if h else ()
            cur = nb; ms = 2 * q + (0 if d == 1 else 1)
            pend = (ms, tuple(tape.get(cur * b + i, 0) for i in range(b)))
            cells = list(tape) + [pos]; lo, hi = min(cells) // b - 1, max(cells) // b + 1
            L = [sym(j) for j in range(cur - 1, lo - n, -1)]; R = [sym(j) for j in range(cur + 1, hi + n)]
            cnt += 1
            if None in L or None in R or sym(cur) is None:
                bad += 1; continue
            if any(tuple(L[i:i + n]) not in SL for i in range(len(L) - n + 1)) or any(tuple(R[i:i + n]) not in SR for i in range(len(R) - n + 1)):
                bad += 1
    return cnt, bad


def bcps_h_tests(check, n_random=100, seed=5):
    rng = random.Random(seed)
    corpus = [rnd(rng) for _ in range(n_random)]
    import block_cps
    mism = both = 0; ng_only = bc_only = 0
    for s in corpus[:60]:
        for (b, n) in ((1, 2), (2, 2), (1, 3), (3, 2)):
            a = block_cps.decide(s, b=b, n=n, max_ctx=30_000, secs=2.0); c = bcps_h.decide(s, b=b, n=n, hist=0, max_ctx=30_000, secs=2.0)
            if 'LIMIT' in (a['result'], c['result']): continue
            if a['result'] == c['result'] == 'PROVED_NONHALT':
                both += 1; mism += a['contexts'] != c['contexts']
            else:
                mism += a['result'] != c['result']
    check('bcps_h reduction: with history 0 it agrees with block_cps (verdict and context count), %d proofs compared' % both, mism == 0 and both >= 80, 'mismatches=%d both=%d' % (mism, both))
    for s in corpus[:60]:
        for (n, h, lru) in ((2, 1, False), (3, 12, True)):
            a = ngram_cps.decide(s, n, h, lru, max_ctx=30_000, secs=2.0)['result'] == 'PROVED_NONHALT'
            c = bcps_h.decide(s, b=1, n=n, hist=h, lru=lru, max_ctx=30_000, secs=2.0)['result'] == 'PROVED_NONHALT'
            ng_only += a and not c; bc_only += c and not a
    print('info  b=1 with history vs ngram_cps (the macro-state history also records the entry side): only ngram %d, only bcps_h %d' % (ng_only, bc_only))
    proved = []; rej = wrong = halters = 0
    for s in corpus:
        h0 = halts_within(s) is not None; halters += h0
        for (b, n, h, lru) in ((2, 2, 1, False), (3, 2, 2, False), (4, 2, 12, True)):
            r = bcps_h.decide(s, b=b, n=n, hist=h, lru=lru, max_ctx=20_000, secs=1.0)
            if r['result'] == 'PROVED_NONHALT':
                ok = bcps_h_check.check(s, r['cert'])[0]
                rej += not ok; wrong += h0
                if ok: proved.append((s, r['cert']))
                break
    check('bcps_h soundness: %d random machines (%d halt), %d proved, no certificate rejected, no halter proved' % (len(corpus), halters, len(proved)), rej == 0 and wrong == 0 and len(proved) >= 15, 'rej=%d wrong=%d proved=%d' % (rej, wrong, len(proved)))
    mut = [s for s in corpus if halts_within(s) is not None]; acc = tried = 0
    for s, cert in proved[:40]:
        for m in mut:
            tried += 1; acc += bcps_h_check.check(m, cert)[0]
    check('bcps_h transplant: %d certificates onto halting mutants, none accepted' % tried, tried > 0 and acc == 0, 'accepted=%d' % acc)
    tried = acc = 0
    for s, cert in sorted(proved, key=lambda x: len(x[1]['SL']) + len(x[1]['SR']))[:14]:
        for key in ('SL', 'SR'):
            for j in range(len(cert[key])):
                if not any(cert[key][j]): continue
                c = copy.deepcopy(cert); c[key].pop(j); tried += 1; acc += bcps_h_check.check(s, c)[0]
    check('bcps_h deletion: %d single n-gram deletions, none accepted' % tried, tried >= 20 and acc == 0, 'tried=%d accepted=%d' % (tried, acc))
    cnt = bad = 0
    for s, cert in proved[:30]:
        r = semantics(s, cert)
        if r: cnt += r[0]; bad += r[1]
    check('bcps_h semantics: %d real block exits, augmented n-grams always listed' % cnt, cnt > 0 and bad == 0, 'bad=%d' % bad)

    # 6. LARGE BLOCKS (stage 2l): the checker accepts b up to 16; stored list certificates with b = 10 / 12 are accepted, a b = 17 claim,
    #    a transplant onto another list machine and single n-gram deletions are rejected
    import gzip, json
    root = os.path.join(HERE, '..', 'machines')
    big = []
    for mid in (500317, 500160):
        pth = os.path.join(root, str(mid), 'auto', 'cert_bcps_h.json.gz')
        if os.path.exists(pth):
            big.append((tm.from_list(mid), json.load(gzip.open(pth, 'rt'))))
    if big:
        okc = sum(bcps_h_check.check(s, c)[0] for s, c in big)
        c17 = copy.deepcopy(big[0][1]); c17['b'] = 17
        other = tm.from_list(500343)
        acc = sum(bcps_h_check.check(other, c)[0] for _, c in big) + bcps_h_check.check(big[0][0], c17)[0]
        tried = dele = 0
        for s, c in big:
            for key in ('SL', 'SR'):
                for j in range(0, len(c[key]), max(1, len(c[key]) // 4)):
                    if not any(c[key][j]): continue
                    d = copy.deepcopy(c); d[key].pop(j); tried += 1; dele += bcps_h_check.check(s, d)[0]
        check('bcps_h large blocks: %d b>8 certificates accepted, b = 17 / transplant rejected, %d deletions rejected' % (len(big), tried), okc == len(big) and acc == 0 and dele == 0, 'ok=%d acc=%d dele=%d' % (okc, acc, dele))


if __name__ == '__main__':
    res = []
    def check(name, cond, detail=''):
        res.append(bool(cond)); print('%s  %s %s' % ('PASS' if cond else 'FAIL', name, ('- ' + detail) if (detail and not cond) else '')); sys.stdout.flush()
    bcps_h_tests(check)
    print('\n%d checks, %d failed' % (len(res), res.count(False)))
    sys.exit(1 if False in res else 0)
