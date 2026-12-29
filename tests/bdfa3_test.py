#!/usr/bin/env python3
"""Tests for the bdfa3 sweep engine (sweeps/bdfa3_sweep/bdfa3.cpp) and blockdfa_mem_check.py.  Imported by tests/run.py or run directly."""
import os, sys, random, gzip
HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ('../tools', '../tools/deciders', '../tests'):
    sys.path.insert(0, os.path.join(HERE, sub))
import bdfa3, blockdfa_mem_check
DATA = os.path.join(HERE, '..', 'data')
SWEEP = os.path.join(HERE, '..', 'sweeps', 'bdfa3_sweep')
FEATURES = ('ev', 'ex', 'rg', 'rg2', 'gf', 'wk', 'ue', 'keep', 'mir', 'b', 'wd')


def features(rung):
    r = blockdfa_mem_check.parse_rung(rung)
    return {(k, r[k]) for k in FEATURES if not (k == 'ue' and r['um'] == 1)} | {('um>1', r['um'] > 1), ('em', r['em'] > 0), ('rm', r['rm'] > 0)}


def bdfa3_tests(check):
    ladder = [l for l in open(os.path.join(SWEEP, 'ladder.txt')).read().split('\n') if l]
    halters = [l.split()[1] for l in open(os.path.join(DATA, 'halters.txt')).read().splitlines()[1:]]
    random.seed(7)
    wrong = []
    for m in random.sample(halters, 30):
        for rung in random.sample(ladder, 12):
            if bdfa3.decide(m, rung)['result'] == 'PROVED_NONHALT':
                wrong.append((m, rung))
    check('bdfa3: no known halter is proved (30 halters x 12 rungs)', not wrong, str(wrong[:2]))
    # one sweep proof per feature value the ladder uses, so that every branch of the checker's decoration rule has a positive test
    proofs = [l.split('\t') for l in gzip.open(os.path.join(SWEEP, 'results', 'proofs.tsv.gz'), 'rt').read().splitlines()]
    proofs.sort(key=lambda p: int(p[3]))                      # smallest automata first
    need = set().union(*[features(r) for r in ladder])
    chosen = []
    for p in proofs:
        f = features(ladder[int(p[2])])
        if f & need:
            chosen.append(p); need -= f
    check('bdfa3: every feature value of the ladder has a proof in the sweep', not need, str(sorted(need)))
    bad = []; certs = []
    for p in chosen:
        rung = ladder[int(p[2])]
        d = bdfa3.decide(p[1], rung)
        if d['result'] != 'PROVED_NONHALT' or not blockdfa_mem_check.check(p[1], d['cert'])[0]:
            bad.append((p[0], p[2]))
        else:
            certs.append((p[1], d['cert']))
    check('bdfa3: %d sweep proofs covering those features are reproduced and accepted' % len(chosen), not bad, str(bad))
    caught = True; kept = []
    for m, c in certs[:8]:
        halting = '------------------_' + m.split('_')[1]
        caught &= not blockdfa_mem_check.check(halting, c)[0]
        for i in range(0, len(c['tuples']), max(1, len(c['tuples']) // 20)):
            if blockdfa_mem_check.check(m, dict(c, tuples=c['tuples'][:i] + c['tuples'][i + 1:]))[0]:
                kept.append(i)
    check('bdfa3: certificates are rejected for a mutant that halts at once', certs and caught)
    check('bdfa3: deleting any single tested tuple is caught', certs and not kept, str(kept[:5]))


if __name__ == '__main__':
    res = []
    def check(n, ok, detail=''):
        res.append(ok); print('OK ' if ok else 'FAIL', n, '' if ok else detail)
    bdfa3_tests(check)
    sys.exit(0 if all(res) else 1)
