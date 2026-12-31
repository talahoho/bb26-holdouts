#!/usr/bin/env python3
"""Tests for the bdfa6 sweep engine (sweeps/bdfa6_sweep/bdfa6.cpp) and blockdfa_pds_check.py.  Imported by tests/run.py or run directly."""
import os, sys, random, gzip
HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ('../tools', '../tools/deciders', '../tests'):
    sys.path.insert(0, os.path.join(HERE, sub))
import bdfa6, blockdfa_pds_check
DATA = os.path.join(HERE, '..', 'data')
SWEEP = os.path.join(HERE, '..', 'sweeps', 'bdfa6_sweep')
FEATURES = ('ev', 'ex', 'rg', 'rg2', 'gf', 'wk', 'ue', 'keep', 'mir', 'b', 'wd')
WINDOW = ('wn', 'wr', 'wc', 'wi', 'lf', 'fo', 'fk', 'st', 'ph')       # window, folding and late-start keys


def features(rung):
    r = blockdfa_pds_check.parse_rung(rung)
    w = dict(t.split('=') for t in rung.split())
    return {(k, r[k]) for k in FEATURES if not (k == 'ue' and r['um'] == 1)} | {('um>1', r['um'] > 1), ('em', r['em'] > 0), ('rm', r['rm'] > 0)} | {(k, w.get(k, '0') != '0') for k in WINDOW}


def start_of(m, c):
    """(control node, head symbol) of the late-start configuration, found with the checker's own prefix replay."""
    _, nk, T = blockdfa_pds_check.parse_machine(m)
    r = blockdfa_pds_check.parse_rung(c['rung'])
    if r['mir']:
        T = {k: (None if v is None else (v[0], -v[1], v[2])) for k, v in T.items()}
    syms = list(zip((tuple(x) for x in c['blocks']), c['tags']))
    qs, reg, left, head, _ = blockdfa_pds_check.prefix(T, r, blockdfa_pds_check.Sum(r, nk), nk, syms, {s: i for i, s in enumerate(syms)})
    E = {(p, a): q for p, a, q in c['edges']}
    x = 0
    for a in left:
        x = E[(x, a)]
    return c['nodes'].index([qs, reg, x]), head


def bdfa6_tests(check):
    ladder = [l for l in open(os.path.join(SWEEP, 'ladder.txt')).read().split('\n') if l and l[0] != '#']
    halters = [l.split()[1] for l in open(os.path.join(DATA, 'halters.txt')).read().splitlines()[1:]]
    random.seed(7)
    wrong = []
    for m in random.sample(halters, 30):
        for rung in random.sample(ladder, 12):
            if bdfa6.decide(m, rung)['result'] == 'PROVED_NONHALT':
                wrong.append((m, rung))
    check('bdfa6: no known halter is proved (30 halters x 12 rungs)', not wrong, str(wrong[:2]))
    # one sweep proof per feature value the ladder uses, so that every branch of the checker's decoration rule has a positive test
    proofs = [l.split('\t') for l in gzip.open(os.path.join(SWEEP, 'results', 'proofs.tsv.gz'), 'rt').read().splitlines()]
    proofs.sort(key=lambda p: int(p[3]))                      # smallest automata first
    need = set().union(*[features(r) for r in ladder])
    chosen = []
    for p in proofs:
        f = features(ladder[int(p[2])])
        if f & need:
            chosen.append(p); need -= f
    check('bdfa6: every feature value of the ladder has a proof in the sweep', not need, str(sorted(need)))
    bad = []; certs = []
    for p in chosen:
        rung = ladder[int(p[2])]
        d = bdfa6.decide(p[1], rung)
        if d['result'] != 'PROVED_NONHALT' or not blockdfa_pds_check.check(p[1], d['cert'])[0]:
            bad.append((p[0], p[2]))
        else:
            certs.append((p[1], d['cert']))
    check('bdfa6: %d sweep proofs covering those features are reproduced and accepted' % len(chosen), not bad, str(bad))
    caught = True; kept = []; uncovered = True
    for m, c in certs[:8]:
        halting = '------------------_' + m.split('_')[1]
        caught &= not blockdfa_pds_check.check(halting, c)[0]
        # NFA transitions out of control nodes are what the closure is checked on: deleting any one of them must break it.  One exception: with a late
        # start the control node of the starting configuration may hold a second transition on the head symbol that alone accepts the start, and then the
        # certificate without it is still closed and still covers the start.  Deleting all of them must be rejected.
        start, head = start_of(m, c)
        first = [i for i, t in enumerate(c['nfa']) if t[0] == start and t[1] == head]
        uncovered &= bool(first) and not blockdfa_pds_check.check(m, dict(c, nfa=[t for i, t in enumerate(c['nfa']) if i not in first]))[0]
        own = [i for i, t in enumerate(c['nfa']) if c['nodes'][t[0]] != 0 and i not in first]
        for i in own[::max(1, len(own) // 20)]:
            if blockdfa_pds_check.check(m, dict(c, nfa=c['nfa'][:i] + c['nfa'][i + 1:]))[0]:
                kept.append(i)
    check('bdfa6: deleting every head transition of the start node is caught', certs and uncovered)
    check('bdfa6: certificates are rejected for a mutant that halts at once', certs and caught)
    check('bdfa6: deleting any single tested NFA transition is caught', certs and not kept, str(kept[:5]))


if __name__ == '__main__':
    res = []
    def check(n, ok, detail=''):
        res.append(ok); print('OK ' if ok else 'FAIL', n, '' if ok else detail)
    bdfa6_tests(check)
    sys.exit(0 if all(res) else 1)
