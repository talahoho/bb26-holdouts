#!/usr/bin/env python3
"""Capability catalogue: run every decider configuration (rung) SEPARATELY on a set of machines and record what each proves.

usage: catalogue.py run   [--set grid|ladder] [--src list|known|random] [--first N] [--jobs 2] [--out FILE.tsv]
       catalogue.py report FILE.tsv [--md docs/DECIDERS_RESULTS.md]
Each (machine, rung) is one row: result and seconds.  Every PROVED_NONHALT row was re-checked by the independent checker
inside the decider plug-in (see plugins._prove_and_check), so a count of proofs is a count of verified certificates.
Rungs run through decide.attempt, so everything is cached in .cache/stage2/ and a re-run is free.
Per-rung limits are step budgets (conflicts / configs / contexts) as well as seconds, so tables are reproducible.
"""
import os, sys, time, json, argparse, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'deciders'))
import tm, decide, plugins

SECS = 5


def _grid():
    g = []
    for b in (1, 2, 3, 4):
        for Lmax, m in ((2, 2), (3, 3), (4, 3), (6, 4)):
            g.append(('repwl b=%d L=%d m=%d' % (b, Lmax, m), 'repwl', dict(b=b, Lmax=Lmax, m=m, secs=SECS, max_configs=20_000, max_half=40)))
    for b in (1, 2, 3, 4, 5):
        for n in (2, 3, 4):
            g.append(('block_cps b=%d n=%d' % (b, n), 'block_cps', dict(b=b, n=n, secs=SECS, max_ctx=100_000)))
    for d in (1, 2, 3, 4, 5):
        for shared in (True, False):
            for det in (False, True):
                if d == 1 and (not shared or det): continue
                g.append(('far d=%d %s %s' % (d, 'shared' if shared else 'split', 'dfa' if det else 'nfa'), 'far', dict(d=d, shared=shared, det=det, conflicts=20_000)))
    return g


def _ladder():
    out = []
    for tier in ('quick',):
        for name, kw in decide.TIERS[tier]:
            out.append(('%s %s' % (name, ' '.join('%s=%s' % kv for kv in kw.items() if kv[0] not in ('secs', 'max_ctx', 'max_configs', 'max_half', 'conflicts'))), name, kw))
    return out


def _deepfar():
    return [('far d=%d split nfa conflicts=150000' % d, 'far', dict(d=d, shared=False, det=False, conflicts=150_000)) for d in (4,)]


def _bouncer():
    return [('bouncer budget=%d' % b, 'bouncer', dict(budget=b, secs=60)) for b in (300_000, 1_500_000)]


REPWL3_GRID = [(b, T) for b in (1, 2, 3, 4, 5, 6, 8, 10, 12, 16) for T in (2, 3, 4)]


def _repwl3():
    return [('repwl3 b=%d T=%d' % (b, T), 'repwl3', dict(b=b, T=T, secs=10.0, max_configs=50_000, max_half=60)) for (b, T) in REPWL3_GRID]


REPWL3_BIG_GRID = [(24, 2), (32, 2), (48, 2), (64, 2), (111, 2), (111, 3), (222, 2)]


def _repwl3big():
    return [('repwl3 b=%d T=%d' % (b, T), 'repwl3', dict(b=b, T=T, secs=10.0, max_configs=60_000, max_half=200)) for (b, T) in REPWL3_BIG_GRID]


def _wfar():
    return [('wfar n=%d w=%d m=%d' % (n, w, m), 'wfar', dict(n=n, wpairs=w, mem=m, nodes=20_000_000, secs=300.0)) for (n, w, m) in WFAR_GRID]


WFAR_GRID = [(10, 1, 0), (12, 1, 0), (12, 1, 1), (14, 1, 0), (10, 2, 0), (10, 2, 1)]
BLOCKDFA_GRID = [(b, mnc, mod, l1, l2) for b in (1, 2, 3, 4, 6, 8, 12) for (mnc, mod) in ((1, 5), (2, 1), (2, 2), (3, 2), (2, 3), (3, 1)) for (l1, l2) in ((2, 1), (3, 1), (4, 0), (8, 0))]


def _blockdfa():
    return [('blockdfa b=%d mnc=%d mod=%d len=%d+%d' % g, 'blockdfa', dict(b=g[0], mnc=g[1], mod=g[2], len1=g[3], len2=g[4], max_states=40_000, max_tuples=60_000, secs=3.0)) for g in BLOCKDFA_GRID]


REPWLMOD_GRID = [(b, T, m) for b in (1, 2, 3, 4, 6, 8, 12, 16) for T in (2, 3) for m in (2, 3, 4, 6)]


def _repwlmod():
    return [('repwlmod b=%d T=%d m=%d' % g, 'repwlmod', dict(b=g[0], T=g[1], m=g[2], secs=3.0, max_configs=30_000, max_half=60)) for g in REPWLMOD_GRID]


BACKWARD_GRID = [1, 2, 3, 4, 5, 6, 7]


def _backward():
    return [('backward k=%d' % k, 'backward', dict(k=k, secs=10.0, max_patterns=1_000_000)) for k in BACKWARD_GRID]


SETS = {'grid': _grid, 'ladder': _ladder, 'deepfar': _deepfar, 'bouncer': _bouncer, 'wfar': _wfar, 'repwl3': _repwl3, 'repwl3big': _repwl3big, 'blockdfa': _blockdfa, 'repwlmod': _repwlmod, 'backward': _backward}


def machines(src, first):
    if src == 'list':
        L = tm.read_list(); items = [(tm.LIST_BASE_ID + i, s) for i, s in enumerate(L)]
    elif src == 'known':
        items = [(tm.LIST_BASE_ID + i, s) for i, s in enumerate(tm.read_list()[:24])]
    else:   # random corpus (seeded); ids from 900000
        rng = random.Random(20261101)
        items = []
        for k in range(first or 300):
            cells = ['---' if rng.random() < 0.04 else rng.choice('012345') + rng.choice('LR') + rng.choice('AB') for _ in range(12)]
            items.append((900000 + k, ''.join(cells[:6]) + '_' + ''.join(cells[6:])))
    return items[:first] if first and src != 'random' else items


def _one(args):
    mid, s, rungs = args
    rows = []
    for rid, name, kw in rungs:
        ok, why = plugins.REGISTRY[name].available()
        if not ok:
            rows.append((mid, rid, 'UNAVAILABLE', 0.0)); continue
        t = time.time()
        d = decide.attempt(s, name, kw)
        rows.append((mid, rid, d['result'], round(d.get('secs', time.time() - t), 3)))
    return rows


def run(a):
    rungs = SETS[a.set]()
    items = [(mid, s, rungs) for mid, s in machines(a.src, a.first)]
    t0 = time.time()
    from multiprocessing import Pool
    with Pool(a.jobs) as p:
        res = p.map(_one, items, chunksize=2)
    rows = [r for rs in res for r in rs]
    with open(a.out, 'w') as f:
        f.write('id\trung\tresult\tsecs\n')
        for r in rows: f.write('%d\t%s\t%s\t%s\n' % r)
    print('%d rows, %d machines, %d rungs, %.0f s wall' % (len(rows), len(items), len(rungs), time.time() - t0))
    report(a.out)


def report(path, md=None):
    import collections
    rows = [l.rstrip('\n').split('\t') for l in open(path)][1:]
    by = collections.defaultdict(dict)
    for mid, rid, res, secs in rows: by[rid][int(mid)] = (res, float(secs))
    machines_ = sorted({int(r[0]) for r in rows})
    proved = {rid: {m for m, (res, _) in d.items() if res == 'PROVED_NONHALT'} for rid, d in by.items()}
    union = set().union(*proved.values()) if proved else set()
    out = ['| rung | proved | unique to it | LIMIT | total s | mean ms |', '|---|---|---|---|---|---|']
    for rid in by:
        others = set().union(*[v for k, v in proved.items() if k != rid]) if len(proved) > 1 else set()
        lim = sum(1 for res, _ in by[rid].values() if res in ('LIMIT', 'TIMEOUT'))
        tot = sum(s for _, s in by[rid].values())
        out.append('| %s | %d | %d | %d | %.1f | %.0f |' % (rid, len(proved[rid]), len(proved[rid] - others), lim, tot, 1000 * tot / max(1, len(by[rid]))))
    txt = '\n'.join(out) + '\n\nMachines: %d.  Proved by at least one rung: %d.\n' % (len(machines_), len(union))
    print(txt)
    return txt, by, proved, machines_


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['run', 'report'])
    ap.add_argument('file', nargs='?')
    ap.add_argument('--set', default='grid', choices=list(SETS))
    ap.add_argument('--src', default='list', choices=['list', 'known', 'random'])
    ap.add_argument('--first', type=int, default=0)
    ap.add_argument('--jobs', type=int, default=2)
    ap.add_argument('--out', default='catalogue.tsv')
    a = ap.parse_args()
    if a.cmd == 'run': run(a)
    else: report(a.file)
