#!/usr/bin/env python3
"""Soundness tests of the decider ladder and the n-gram CPS checker.  Imported by tests/run.py or run directly.

1. positive controls: random 2x6 machines that our n-gram CPS proves; every certificate is accepted by the checker
2. soundness fuzz: random machines that HALT within 2e5 steps are never proved non-halting (ours and Ligocki's CPS)
3. the checker rejects corrupted certificates (dropped n-gram, wrong symbol table, wrong machine, missing blank n-gram)
4. three machines stay inconclusive for plain n = 2..5 (history is needed or the method does not reach them)
5. a machine decided by the ladder (LRU history n=3) and its certificate is checked
6. soundness guard: the ladder raises if a halt was already recorded
"""
import os, sys, random, copy, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools')); sys.path.insert(0, os.path.join(HERE, '..', 'tools', 'deciders'))
import tm, ngram_cps, certcheck, decide, external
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

def ladder_tests(check):
    rng = random.Random(20261031)
    pool = []
    while len(pool) < 400:
        pool.append(rnd(rng))
    # 1 + 3: positive controls and corrupted certificates
    proved = []
    for s in pool:
        r = ngram_cps.decide(s, 3, secs=5)
        if r['result'] == 'PROVED_NONHALT': proved.append((s, r['cert']))
    check('ladder: n-gram CPS proves at least 20 random machines (positive controls), got %d' % len(proved), len(proved) >= 20)
    check('ladder: the independent checker accepts every certificate produced (%d)' % len(proved), all(certcheck.check(s, c)[0] for s, c in proved))
    s, c = proved[0]
    # pick a certificate with some content to corrupt
    s, c = max(proved, key=lambda p: len(p[1]['SL']) + len(p[1]['SR']))
    bad = copy.deepcopy(c); bad['SL'] = [g for g in bad['SL'] if any(g)] if any(any(g) for g in bad['SL']) else bad['SL']
    c1 = copy.deepcopy(c); c1['SL'].remove(max(c1['SL']))   # drop an n-gram (the largest one)
    c2 = copy.deepcopy(c); c2['SL'] = [g for g in c2['SL'] if any(g)]; c2['SR'] = [g for g in c2['SR'] if any(g)]  # drop the blank n-gram
    c3 = copy.deepcopy(c); c3['symbols'] = c3['symbols'][:1]
    c4 = copy.deepcopy(c); c4['n'] = c4['n'] + 1
    other = next(t for t, _ in proved if t != s)
    check('ladder: checker rejects a certificate with a dropped n-gram', not certcheck.check(s, c1)[0] or len(c['SL']) == 1)
    check('ladder: checker rejects a certificate without the blank n-gram', not certcheck.check(s, c2)[0])
    check('ladder: checker rejects a truncated symbol table', not certcheck.check(s, c3)[0] or len(c['symbols']) == 1)
    check('ladder: checker rejects a wrong n', not certcheck.check(s, c4)[0])
    check('ladder: checker rejects a certificate used for another machine', not certcheck.check(other, c)[0])
    # mutate one transition of the machine the certificate was made for (a mutant that is not covered must be rejected)
    mut = list(s)
    i = next(k for k in range(len(s)) if s[k] in 'LR'); mut[i] = 'L' if s[i] == 'R' else 'R'; mut = ''.join(mut)
    okm = certcheck.check(mut, c)[0]
    check('ladder: a certificate is not accepted for a one-transition mutant unless the mutant is also closed', (not okm) or ngram_cps.decide(mut, c['n'], c['hist'], c['lru'], secs=5)['result'] == 'PROVED_NONHALT')
    # 2: soundness fuzz on halting machines
    halters = []
    rng2 = random.Random(7)
    while len(halters) < 150:
        s = rnd(rng2, 0.15)
        if halts_within(s): halters.append(s)
    leaks = []
    for s in halters:
        for n, h, l in ((2, 0, False), (3, 0, False), (2, 12, True), (3, 1, False)):
            r = ngram_cps.decide(s, n, h, l, secs=3)
            if r['result'] == 'PROVED_NONHALT': leaks.append((s, n, h, l))
    check('ladder: no halting machine (150 random, halts within 2e5 steps) is proved non-halting by our n-gram CPS', not leaks, str(leaks[:3]))
    ext_leaks = [s for s in halters[:40] if external.run_cps(s, max_block=3, secs=20)['result'] == 'CLAIMED_NONHALT']
    check('ladder: Ligocki CPS never claims non-halting on 40 halting machines', not ext_leaks, str(ext_leaks[:3]))
    ctl_leaks = []
    for s in halters[:30]:
        for k in (1, 2, 3, 4):
            if external.run_ctl(s, k, 100, 1, 0, secs=10)['result'] == 'CLAIMED_NONHALT': ctl_leaks.append((s, k))
    check('ladder: Ligocki CTL1..4 never claim non-halting on 30 halting machines', not ctl_leaks, str(ctl_leaks[:3]))
    cw = [s for s in pool[:60] if external.run_ctl(s, 1, 100, 1, 0, secs=10)['result'] == 'CLAIMED_NONHALT']
    check('ladder: Ligocki CTL1 wrapper has positive controls (succeeds on >= 5 of 60 random machines, got %d)' % len(cw), len(cw) >= 5)
    # 5: negative controls
    neg = []
    for name in ('CPS_HARD_A', 'CPS_HARD_B', 'CPS_HARD_C'):
        for n in (2, 3, 4, 5):
            if ngram_cps.decide(getattr(controls, name), n, secs=20)['result'] == 'PROVED_NONHALT': neg.append((name, n))
    check('ladder: the three hard CPS controls stay inconclusive for plain n = 2..5', not neg, str(neg))
    # 6: LRU history control
    s = controls.LRU_HISTORY
    r = decide.ladder(s, 'quick', use_external=False)
    ok = r['verdict'] == 'Proved' and certcheck.check(s, r['cert'])[0]
    check('ladder: the LRU-history control is proved by the quick ladder with a checked LRU-history certificate', ok, r['verdict'])
    if ok:
        a = r['attempts'][-1]
        check('ladder: that proof is the LRU history n=3 rung', a['n'] == 3 and a['lru'] and a['hist'] == 12)
    # 7: soundness guard
    try:
        decide.ladder(s, 'quick', use_external=False, profile_halted=True); raised = False
    except RuntimeError as e:
        raised = 'SOUNDNESS ALERT' in str(e)
    check('ladder: the ladder raises SOUNDNESS ALERT if a halt was recorded', raised)
    # a halter: no rung may prove it
    r = decide.ladder(controls.HALTS_3E9, 'quick', use_external=False)
    check('ladder: the machine halting at 3,398,524,063 is not proved non-halting', r['verdict'] == 'Undecided', r['verdict'])

if __name__ == '__main__':
    res = []
    def check(name, cond, detail=''):
        res.append(bool(cond)); print('%s  %s %s' % ('PASS' if cond else 'FAIL', name, ('- ' + detail) if (detail and not cond) else '')); sys.stdout.flush()
    ladder_tests(check)
    print('\n%d checks, %d failed' % (len(res), res.count(False)))
    sys.exit(1 if False in res else 0)
