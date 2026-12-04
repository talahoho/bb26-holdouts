#!/usr/bin/env python3
"""Stage 2 tests: soundness of deciders and checker.  Imported by tests/run.py (group stage2_tests) or run directly.

1. positive controls: random 2x6 machines that our n-gram CPS proves; every certificate is accepted by the checker
2. soundness fuzz: random machines that HALT within 2e5 steps are never proved non-halting (ours and Ligocki's CPS)
3. the checker rejects corrupted certificates (dropped n-gram, wrong symbol table, wrong machine, missing blank n-gram)
4. agreement with the legacy history-free tool (tools/legacy/ngramcps_v0.py) on verdicts
5. the new tool reproduces the earlier negative results (500019, 500020, 500023 inconclusive for n=2..5 without history)
6. a known list machine decided by the ladder (500127, LRU history n=3) and its certificate is checked
7. soundness guard: the ladder raises if stage 1 recorded a halt
"""
import os, sys, random, copy, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools')); sys.path.insert(0, os.path.join(HERE, '..', 'tools', 'deciders')); sys.path.insert(0, os.path.join(HERE, '..', 'tools', 'legacy'))
import tm, ngram_cps, certcheck, decide, external
import ngramcps_v0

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

def stage2_tests(check):
    rng = random.Random(20261031)
    pool = []
    while len(pool) < 400:
        pool.append(rnd(rng))
    # 1 + 3: positive controls and corrupted certificates
    proved = []
    for s in pool:
        r = ngram_cps.decide(s, 3, secs=5)
        if r['result'] == 'PROVED_NONHALT': proved.append((s, r['cert']))
    check('stage2: n-gram CPS proves at least 20 random machines (positive controls), got %d' % len(proved), len(proved) >= 20)
    check('stage2: the independent checker accepts every certificate produced (%d)' % len(proved), all(certcheck.check(s, c)[0] for s, c in proved))
    s, c = proved[0]
    # pick a certificate with some content to corrupt
    s, c = max(proved, key=lambda p: len(p[1]['SL']) + len(p[1]['SR']))
    bad = copy.deepcopy(c); bad['SL'] = [g for g in bad['SL'] if any(g)] if any(any(g) for g in bad['SL']) else bad['SL']
    c1 = copy.deepcopy(c); c1['SL'].remove(max(c1['SL']))   # drop an n-gram (the largest one)
    c2 = copy.deepcopy(c); c2['SL'] = [g for g in c2['SL'] if any(g)]; c2['SR'] = [g for g in c2['SR'] if any(g)]  # drop the blank n-gram
    c3 = copy.deepcopy(c); c3['symbols'] = c3['symbols'][:1]
    c4 = copy.deepcopy(c); c4['n'] = c4['n'] + 1
    other = next(t for t, _ in proved if t != s)
    check('stage2: checker rejects a certificate with a dropped n-gram', not certcheck.check(s, c1)[0] or len(c['SL']) == 1)
    check('stage2: checker rejects a certificate without the blank n-gram', not certcheck.check(s, c2)[0])
    check('stage2: checker rejects a truncated symbol table', not certcheck.check(s, c3)[0] or len(c['symbols']) == 1)
    check('stage2: checker rejects a wrong n', not certcheck.check(s, c4)[0])
    check('stage2: checker rejects a certificate used for another machine', not certcheck.check(other, c)[0])
    # mutate one transition of the machine the certificate was made for (a mutant that is not covered must be rejected)
    mut = list(s)
    i = next(k for k in range(len(s)) if s[k] in 'LR'); mut[i] = 'L' if s[i] == 'R' else 'R'; mut = ''.join(mut)
    okm = certcheck.check(mut, c)[0]
    check('stage2: a certificate is not accepted for a one-transition mutant unless the mutant is also closed', (not okm) or ngram_cps.decide(mut, c['n'], c['hist'], c['lru'], secs=5)['result'] == 'PROVED_NONHALT')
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
    check('stage2: no halting machine (150 random, halts within 2e5 steps) is proved non-halting by our n-gram CPS', not leaks, str(leaks[:3]))
    ext_leaks = [s for s in halters[:40] if external.run_cps(s, max_block=3, secs=20)['result'] == 'CLAIMED_NONHALT']
    check('stage2: Ligocki CPS never claims non-halting on 40 halting machines', not ext_leaks, str(ext_leaks[:3]))
    ctl_leaks = []
    for s in halters[:30]:
        for k in (1, 2, 3, 4):
            if external.run_ctl(s, k, 100, 1, 0, secs=10)['result'] == 'CLAIMED_NONHALT': ctl_leaks.append((s, k))
    check('stage2: Ligocki CTL1..4 never claim non-halting on 30 halting machines', not ctl_leaks, str(ctl_leaks[:3]))
    cw = [s for s in pool[:60] if external.run_ctl(s, 1, 100, 1, 0, secs=10)['result'] == 'CLAIMED_NONHALT']
    check('stage2: Ligocki CTL1 wrapper has positive controls (succeeds on >= 5 of 60 random machines, got %d)' % len(cw), len(cw) >= 5)
    # 4: agreement with legacy
    dis = []
    for s in pool[:120]:
        for n in (2, 3):
            a = ngram_cps.decide(s, n, secs=5)['result']
            b = ngramcps_v0.run(ngramcps_v0.parse(s), n, 400_000)[0]
            if (a == 'PROVED_NONHALT') != (b == 'PROVED_NONHALT') and 'LIMIT' not in (a, b): dis.append((s, n, a, b))
    check('stage2: new n-gram CPS agrees with the legacy tool on 120 machines x n=2,3', not dis, str(dis[:3]))
    # 5: earlier negative results reproduced
    neg = []
    for mid in (500019, 500020, 500023):
        for n in (2, 3, 4, 5):
            if ngram_cps.decide(tm.from_list(mid), n, secs=20)['result'] == 'PROVED_NONHALT': neg.append((mid, n))
    check('stage2: 500019, 500020, 500023 stay inconclusive for plain n = 2..5 (as recorded)', not neg, str(neg))
    # 6: 500127
    s = tm.from_list(500127)
    r = decide.ladder(s, 'quick', use_external=False)
    ok = r['verdict'] == 'Proved' and certcheck.check(s, r['cert'])[0]
    check('stage2: 500127 is proved by the quick ladder with a checked LRU-history certificate', ok, r['verdict'])
    if ok:
        a = r['attempts'][-1]
        check('stage2: 500127 proof is the LRU history n=3 rung', a['n'] == 3 and a['lru'] and a['hist'] == 12)
    # 7: soundness guard
    try:
        decide.ladder(s, 'quick', use_external=False, stage1_halted=True); raised = False
    except RuntimeError as e:
        raised = 'SOUNDNESS ALERT' in str(e)
    check('stage2: the ladder raises SOUNDNESS ALERT if stage 1 saw a halt', raised)
    # 500013 halts: no rung may prove it
    r = decide.ladder(tm.from_list(500013), 'quick', use_external=False)
    check('stage2: 500013 (halts at 3,398,524,063) is not proved non-halting', r['verdict'] == 'Undecided', r['verdict'])

if __name__ == '__main__':
    res = []
    def check(name, cond, detail=''):
        res.append(bool(cond)); print('%s  %s %s' % ('PASS' if cond else 'FAIL', name, ('- ' + detail) if (detail and not cond) else '')); sys.stdout.flush()
    stage2_tests(check)
    print('\n%d checks, %d failed' % (len(res), res.count(False)))
    sys.exit(1 if False in res else 0)
