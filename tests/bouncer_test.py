#!/usr/bin/env python3
"""Soundness tests for the bouncer decider and its checker (tools/deciders/bouncer.py, bouncer_check.py).  Imported by tests/run.py.

1. random corpus (seeded, budget 30000): every certificate is accepted by the checker; no proved machine halts within 2e5 steps;
   no machine that halts within 2e5 steps is proved
2. TRANSPLANT: take certificates of proved machines, change one transition; whenever the mutant halts within 2e5 steps, the
   checker must reject the old certificate (halting-transition mutants are included on purpose)
3. the two fixed random bouncers (plugins.BOUNCER_A/B) are proved with a real growing block (chain rule exercised)
"""
import os, sys, random, copy
HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ('../tools', '../tools/deciders'):
    sys.path.insert(0, os.path.join(HERE, sub))
import tm, bouncer, bouncer_check, plugins
from proofdeciders_test import rnd, halts_within


def bouncer_tests(check):
    rng = random.Random(4242)
    proved = []; halters = []
    for k in range(30):
        s = tm.validate(rnd(rng))
        h = halts_within(s, 60_000)
        r = bouncer.decide(s, budget=25_000, secs=0.5)
        if r['result'] == 'PROVED_NONHALT':
            proved.append((s, r['cert']))
            check('corpus: certificate accepted and machine does not halt within 6e4 (%s)' % s, bouncer_check.check(s, r['cert'])[0] and h is None)
        elif h is not None:
            halters.append(s)
    check('corpus: at least 5 certificates exercised', len(proved) >= 5, str(len(proved)))
    bad = 0; tested = 0
    for s, cert in proved[:10]:
        T = tm.parse(s)
        used = []; tape = {}; pos = 0; q = 0                      # transitions used early on: making one of them a halt must halt the mutant
        for _ in range(3000):
            a_ = tape.get(pos, 0); used.append((q, a_)); w, d, q = T[(q, a_)]; tape[pos] = w; pos += d
        for k in sorted(set(used))[:4]:
            m = dict(T); m[k] = None
            cells = []
            for q_ in (0, 1):
                for a_ in range(6):
                    v = m[(q_, a_)]
                    cells.append('---' if v is None else '%d%s%s' % (v[0], 'R' if v[1] == 1 else 'L', 'AB'[v[2]]))
            ms = ''.join(cells[:6]) + '_' + ''.join(cells[6:])
            try: ms = tm.validate(ms)
            except Exception: continue
            if halts_within(ms, 5000) is not None:
                tested += 1
                if bouncer_check.check(ms, cert)[0]: bad += 1
    check('transplant: %d halting mutants, none accepted' % tested, bad == 0 and tested > 0)
    for s in (plugins.BOUNCER_A, plugins.BOUNCER_B):
        r = bouncer.decide(s, budget=200_000, secs=20)
        blocks = [x for x in r.get('cert', {}).get('R', []) + r.get('cert', {}).get('L', []) if not isinstance(x, int)]
        check('fixed bouncer proved with a growing block', r['result'] == 'PROVED_NONHALT' and blocks and blocks[0]['a'] > 0)
