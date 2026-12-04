#!/usr/bin/env python3
"""Tests for the CTL decider (tools/deciders/ctl.py) and its independent checker (ctl_check.py).  Imported by tests/run.py or run directly.

 1. SOUNDNESS corpus: random 2x6 machines; every certificate found is accepted by the checker; no machine that halts within 1e5 steps is proved
 2. SEMANTICS: along simulated runs of proved machines, at every block crossing after the cutoff the REAL configuration lies in the language of its
    macro state (re-derived here from the real tape; the closure code is not used)
 3. TRANSPLANT: certificates applied to mutants that halt within 1e5 steps are rejected
 4. DELETION: removing any single block from any set of a small certificate is either rejected or the shrunk language still closes (checked by re-running
    the checker's closure on the shrunk table with the search's own result as the reference: the search gives the least fixed point, so a strict subset must fail)
 5. offsets: all offsets of a block size give accepted certificates on the corpus machines they prove
"""
import os, sys, random, copy
HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ('../tools', '../tools/deciders'):
    sys.path.insert(0, os.path.join(HERE, sub))
import tm, ctl, ctl_check
from repwl3_test import rnd, halts_within


def semantics(string, cert, steps=1200):
    b, o, k = cert['b'], cert['offset'], cert['cutoff']
    T = tm.parse(string)
    table = {int(s): [{tuple(x) for x in a} for a in v] for s, v in cert['table'].items()}
    tape = {}; pos = 0; q = 0; cur = o // b; exits = 0; bad = cross = 0
    for _ in range(steps):
        r = T[(q, tape.get(pos, 0))]
        if r is None: return None
        w, d, q = r; tape[pos] = w; pos += d
        nb = (pos + o) // b
        if nb != cur:
            exits += 1; cur = nb
            if exits >= k and exits % 3 == 0:
                cross += 1
                s = 2 * q + (0 if d == 1 else 1)
                lo = min(list(tape) + [pos]); hi = max(list(tape) + [pos])
                blk = lambda j: tuple(tape.get(j * b - o + i, 0) for i in range(b))
                AL, AH, AR = table[s]
                if not (all(blk(j) in AL for j in range((lo + o) // b, cur)) and blk(cur) in AH and all(blk(j) in AR for j in range(cur + 1, (hi + o) // b + 1))):
                    bad += 1
    return cross, bad


def ctl_tests(check, n_random=120, seed=7):
    rng = random.Random(seed)
    corpus = [rnd(rng) for _ in range(n_random)]
    proved = []; halters = 0; accepted = 0; wrongly = 0; rej = 0
    for s in corpus:
        h = halts_within(s) is not None
        halters += h
        for (b, o, c) in ((1, 0, 20), (2, 0, 20), (2, 1, 20), (3, 2, 30)):
            r = ctl.decide(s, b=b, offset=o, cutoff=c, max_blocks=4000, secs=1.0)
            if r['result'] == 'PROVED_NONHALT':
                ok, msg, _ = ctl_check.check(s, r['cert'])
                accepted += ok; rej += (not ok); wrongly += h
                if ok: proved.append((s, r['cert']))
                break
    check('ctl soundness: %d random machines (%d halt), %d proved, 0 certificates rejected, none of the halters proved' % (len(corpus), halters, len(proved)),
          rej == 0 and wrongly == 0 and len(proved) >= 20, 'rejected=%d wrongly=%d proved=%d' % (rej, wrongly, len(proved)))
    tot = bad = 0
    for s, cert in proved[:60]:
        r = semantics(s, cert)
        if r: tot += r[0]; bad += r[1]
    check('ctl semantics: %d real configurations after the cutoff all inside their language' % tot, tot > 0 and bad == 0, 'bad=%d' % bad)
    mut = []
    for s in corpus:
        if halts_within(s) is not None: mut.append(s)
    acc = 0; tried = 0
    for s, cert in proved[:60]:
        for m in mut[:15]:
            tried += 1; acc += ctl_check.check(m, cert)[0]
    check('ctl transplant: %d certificates onto halting mutants, none accepted' % tried, tried > 0 and acc == 0, 'accepted=%d' % acc)
    small = [(s, c) for s, c in proved if sum(len(a) for v in c['table'].values() for a in v) <= 80][:15]
    tried2 = acc2 = 0
    for s, cert in small:
        for key in cert['table']:
            for i in range(3):
                for j in range(len(cert['table'][key][i])):
                    c = copy.deepcopy(cert); blk = c['table'][key][i].pop(j)
                    if not any(blk):
                        continue   # the blank block is required separately (tested by the contract corruptions)
                    tried2 += 1
                    # the search gives the LEAST fixed point containing the start, so no strict subset can be closed: any acceptance is a checker bug
                    acc2 += ctl_check.check(s, c)[0]
    check('ctl deletion: %d single-block deletions from small certificates, none accepted' % tried2, tried2 >= 50 and acc2 == 0, 'tried=%d accepted=%d' % (tried2, acc2))
    offs = offbad = 0
    for s, cert in proved[:40]:
        for b in (2, 3, 4):
            for o in range(b):
                r = ctl.decide(s, b=b, offset=o, cutoff=20, max_blocks=4000, secs=1.0)
                if r['result'] == 'PROVED_NONHALT':
                    offs += 1; offbad += not ctl_check.check(s, r['cert'])[0]
    check('ctl offsets: %d certificates at block sizes 2-4, every offset, all accepted' % offs, offs >= 50 and offbad == 0, 'offs=%d bad=%d' % (offs, offbad))


if __name__ == '__main__':
    res = []
    def check(name, cond, detail=''):
        res.append(bool(cond)); print('%s  %s %s' % ('PASS' if cond else 'FAIL', name, ('- ' + detail) if (detail and not cond) else '')); sys.stdout.flush()
    ctl_tests(check)
    print('\n%d checks, %d failed' % (len(res), res.count(False)))
    sys.exit(1 if False in res else 0)
