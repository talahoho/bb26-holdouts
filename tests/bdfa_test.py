#!/usr/bin/env python3
"""Tests for the block-DFA ladder sweep engine (sweeps/bdfa_sweep/bdfa.cpp) and blockdfa_tag_check.py.  Imported by tests/run.py or run directly."""
import os, sys, random, gzip
HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ('../tools', '../tools/deciders', '../tests'):
    sys.path.insert(0, os.path.join(HERE, sub))
import bdfa, blockdfa_check, blockdfa_tag_check
from repwl3_test import halts_within
DATA = os.path.join(HERE, '..', 'data')
SWEEP = os.path.join(HERE, '..', 'sweeps', 'bdfa_sweep')


def bdfa_tests(check):
    ladder = [l for l in open(os.path.join(SWEEP, 'ladder.txt')).read().split('\n') if l]
    halters = [l.split()[1] for l in open(os.path.join(DATA, 'halters.txt')).read().splitlines()[1:]]
    random.seed(5)
    wrong = []; rejected = []
    for m in random.sample(halters, 40):
        for rung in ladder[:12]:
            d = bdfa.decide(m, rung)
            if d['result'] == 'PROVED_NONHALT':
                wrong.append((m, rung))
    check('bdfa: no known halter is proved (40 halters x 12 rungs)', not wrong, str(wrong[:2]))
    m = gzip.open(os.path.join(DATA, 'holdouts_389503.txt.gz'), 'rt').read().split()[299315]
    found = None
    for rung in ladder:
        d = bdfa.decide(m, rung)
        if d['result'] == 'PROVED_NONHALT':
            found = d; break
    ok = bool(found) and blockdfa_tag_check.check(m, found['cert'])[0]
    check('bdfa: 299316 is proved by the sweep ladder and the certificate is accepted', ok)
    if found:
        c = found['cert']
        halting_mutant = '------------------_' + m.split('_')[1]
        check('bdfa: the certificate is rejected for a mutant that halts at once', not blockdfa_tag_check.check(halting_mutant, c)[0])
        bad = 0
        for i in range(0, len(c['tuples']), max(1, len(c['tuples']) // 50)):
            d = dict(c, tuples=c['tuples'][:i] + c['tuples'][i + 1:])
            bad += blockdfa_tag_check.check(m, d)[0]
        check('bdfa: deleting any single tested tuple is caught', bad == 0, str(bad))


if __name__ == '__main__':
    res = []
    def check(n, ok, detail=''):
        res.append(ok); print('OK ' if ok else 'FAIL', n, '' if ok else detail)
    bdfa_tests(check)
    sys.exit(0 if all(res) else 1)
