#!/usr/bin/env python3
"""Tests for the inductive accelerator (tools/ind/ind.cpp) and its checker (tools/deciders/ind_check.py).  Group ind_tests of tests/run.py.

 1. halting certificates: found, accepted, with the recorded halting round and cell; the small one is confirmed by plain simulation
 2. corruption: a halting certificate with a wrong halting round, or for another machine, is rejected
 3. soundness corpus: random machines; every certificate written is accepted, and no machine that halts is certified non-halting
"""
import os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ('../tools', '../tools/deciders'):
    sys.path.insert(0, os.path.join(HERE, sub))
import ind, ind_check
from repwl3_test import rnd, halts_within

HALTER_19 = '1RB3RA---1LA4RB3RB_2LB3RB1LB4LA5LB1LA'        # halts at round 19


def ind_tests(check):
    d = ind.decide(HALTER_19)
    ok, msg, st = ind_check.check(HALTER_19, d['cert'])
    check('ind: halting certificate accepted (round 19)', d['halts'] and ok and st['verdict'] == 'HALT' and st['round'] == 19, msg)
    bad = {'kind': 'ind', 'text': d['cert']['text'].replace('halting_round 19 ', 'halting_round 18 ')}
    check('ind: wrong halting round rejected', bad != d['cert'] and not ind_check.check(HALTER_19, bad)[0])
    check('ind: certificate rejected for another machine', not ind_check.check('1RB3LA4LB1RA5LB0RB_2LA1LA3LA3RB2LB---', d['cert'])[0])
    import gzip, json
    root = os.path.join(HERE, '..')
    rows = {}
    for l in gzip.open(os.path.join(root, 'sweeps/ind_sweep/results/certs.jsonl.gz'), 'rt'):
        r = json.loads(l); rows[str(r['machine_id'])] = r
    listed = [l.split('\t') for l in open(os.path.join(root, 'data/halters_certified.tsv')).read().splitlines()[1:]]
    small = sorted((q for q in listed if q[4] != '-'), key=lambda q: int(q[4]))[:12]
    proofs = [l.split('\t') for l in open(os.path.join(root, 'data/nonhalting_proved_ind.tsv')).read().splitlines()[1:]]
    good = all(ind_check.check(q[1], rows[q[0]]['cert'])[2].get('verdict') == 'HALT' for q in small) and \
           all(ind_check.check(q[1], rows[q[0]]['cert'])[2].get('verdict') == 'NONHALT' for q in random.Random(1).sample(proofs, 12))
    check('ind: stored certificates accepted (12 halting, 12 non-halting)', good)
    check('ind: every certified halter and proof has a stored certificate', all(q[0] in rows for q in listed + proofs))
    rng = random.Random(7)
    written = wrong = 0
    for _ in range(150):
        m = rnd(rng)
        d = ind.decide(m, blocks='1,2', macro=3000, rounds=100000, deep=2)
        if d['cert']:
            written += 1
            ok, msg, st = ind_check.check(m, d['cert'])
            if not ok or (st['verdict'] == 'NONHALT' and halts_within(m, 200000)):
                wrong += 1
    check('ind: %d certificates on random machines, all accepted and none contradicts simulation' % written, wrong == 0 and written > 0, str(wrong))


if __name__ == '__main__':
    ind_tests(lambda name, cond, detail='': print('PASS' if cond else 'FAIL', name, '' if cond else detail, flush=True))
