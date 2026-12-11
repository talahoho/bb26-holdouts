#!/usr/bin/env python3
"""Simulation profile of one machine.  usage: profile.py <line number in the list> [--budget 1e9]

run(id, budget) compiles and runs tools/prof.c, cross-checks it against the independent Python reference
simulator (steps 1e4, 1e5, 1e6, and the halt if it is early) and against the independent C simulator tools/fast.c
(final state, or the halt), classifies the growth of the tape width, finds exact laws for the edge-extension
times, and records transition usage and tape snapshots.  Output: runs/<id>/auto/profile.json.
A bounded run is never reported as non-halting.
"""
import os, sys, json, math, subprocess, time, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tm, laws

VERSION = 'profile-5'
CACHE = os.path.join(tm.ROOT, '.cache')


def _cc(src, exe):
    srcp = os.path.join(tm.ROOT, 'tools', src)
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(srcp):
        os.makedirs(os.path.dirname(exe), exist_ok=True)
        r = subprocess.run(['gcc', '-O2', '-w', '-o', exe, srcp], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit('gcc failed for %s:\n%s' % (src, r.stderr))
    return exe


def _events(path):
    out = []
    with open(path) as f:
        for line in f:
            a, b = line.split()
            out.append((abs(int(a)), int(b)))
    # extensions are one cell at a time: positions must be 1, 2, 3, ...
    for i, (m, _) in enumerate(out):
        assert m == i + 1, 'extension positions not consecutive in %s' % path
    return [t for _, t in out]


def _cross_python(s, summ):
    res = {'compared': [], 'ok': True}
    chk = {c['t']: c for c in summ['checks']}
    steps = sorted(chk)
    halt_early = summ['halted'] and summ['steps'] <= 3_000_000
    want = steps + ([summ['steps']] if halt_early else [])
    if not want:
        res['note'] = 'no check step reached (run shorter than 1e4 steps)'
        return res
    reps, halt = tm.run_ref(s, want)
    for t in steps:
        a, b = chk[t], reps.get(t)
        keys = ('state', 'head', 'mn', 'mx', 'nz', 'hash')
        same = b is not None and all(str(a[k]) == str(b[k]) for k in keys)
        res['compared'].append({'t': t, 'ok': same})
        res['ok'] &= same
    if halt_early:
        h = summ['halt']
        same = halt is not None and halt['steps'] == h['steps'] and halt['state'] == h['state'] and halt['symbol'] == h['symbol'] and halt['head'] == h['head']
        res['compared'].append({'halt_steps': h['steps'], 'ok': same})
        res['ok'] &= same
    return res


def _cross_fast(s, summ, mfile):
    exe = _cc('fast.c', os.path.join(CACHE, 'bin', 'fast'))
    n = summ['steps'] + (5 if summ['halted'] else 0)
    r = subprocess.run([exe, mfile, str(n), '-'], capture_output=True, text=True)
    line = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ''
    if summ['halted']:
        # HALT at step T state S sym V pos P span [a,b]
        want = 'HALT at step %d state %s sym %d pos %d span [%d,%d]' % (
            summ['halt']['steps'], summ['halt']['state'], summ['halt']['symbol'], summ['halt']['head'], summ['mn'], summ['mx'])
    else:
        want = 'no halt in %d steps; span [%d,%d] head %d state %s' % (summ['steps'], summ['mn'], summ['mx'], summ['head'], summ['state'])
    return {'ok': line == want, 'fast_c': line, 'prof': want}


def growth(summ, evL, evR):
    cps = summ['checkpoints']
    out = {}
    if len(cps) < 8:
        out['class'] = 'too short'
        return out
    W = [c['mx'] - c['mn'] + 1 for c in cps]
    T = [c['t'] for c in cps]
    es = [math.log(W[i + 1] / W[i]) / math.log(T[i + 1] / T[i]) for i in range(len(W) - 1)]
    last = es[-5:]
    e = sum(last) / len(last)
    out['width_exponent_last5'] = round(e, 3)
    out['width_exponents'] = [round(x, 3) for x in es]
    out['width_last'] = W[-1]
    out['t_last_checkpoint'] = T[-1]
    # log fit w = a*log2(t) + b on t >= 2^12
    pts = [(math.log2(t), w) for t, w in zip(T, W) if t >= 4096]
    if len(pts) >= 4:
        n = len(pts); sx = sum(x for x, _ in pts); sy = sum(y for _, y in pts)
        sxx = sum(x * x for x, _ in pts); sxy = sum(x * y for x, y in pts)
        a = (n * sxy - sx * sy) / (n * sxx - sx * sx); b = (sy - a * sx) / n
        out['log_fit'] = {'a': round(a, 3), 'b': round(b, 2), 'max_residual': round(max(abs(y - (a * x + b)) for x, y in pts), 2)}
    # frozen edges
    nsteps = summ['steps']
    out['left_last_extension'] = evL[-1] if evL else None
    out['right_last_extension'] = evR[-1] if evR else None
    out['left_frozen'] = bool(evL and evL[-1] < nsteps / 64) or not evL
    out['right_frozen'] = bool(evR and evR[-1] < nsteps / 64) or not evR
    if W[-1] == W[-8] if len(W) >= 8 else False:
        cls = 'bounded window'
    elif e < 0.10:
        cls = 'log-like'
    elif e < 0.25:
        cls = 'between log and t^(1/3) (slow; check the fit)'
    elif e < 0.42:
        cls = 't^(1/3)'
    elif e < 0.60:
        cls = 't^(1/2)'
    elif e < 0.80:
        cls = 'between t^(1/2) and linear'
    else:
        cls = 'near-linear'
    out['class'] = cls
    return out


def usage_report(summ):
    us = summ['usage']; tot = sum(sum(r) for r in us) or 1
    rows = []
    for s in range(2):
        for v in range(6):
            rows.append({'cell': '%s%d' % ('AB'[s], v), 'count': us[s][v], 'share': us[s][v] / tot})
    rare = [r for r in rows if 0 < r['count'] and r['share'] < 1e-6]
    never = [r['cell'] for r in rows if r['count'] == 0]
    return {'rows': rows, 'rare': rare, 'never_used': never}


def hints(summ, g, laws_L, laws_R, us):
    h = []
    if summ['halted']:
        h.append('Halts: verified by independent simulators. Nothing further is needed beyond recording the step count.')
        return h
    cls = g.get('class', '')
    if g.get('left_frozen') and g.get('right_frozen'):
        h.append('Both edges stopped extending: check for a cycle or a bounded window before anything else.')
    elif g.get('left_frozen') or g.get('right_frozen'):
        side = 'left' if g.get('left_frozen') else 'right'
        h.append('The %s edge is frozen (last extension at step %s): analyse the active window, not the extension times.' % (side, g.get('left_last_extension') if side == 'left' else g.get('right_last_extension')))
    if cls == 'log-like':
        h.append('Log width: counter. Route: word-level macro map on the word next to the left edge plus block-lift rounds.')
    elif cls == 't^(1/3)':
        h.append('Width ~ t^(1/3): cubic bell. If an exact polynomial edge law is below, go to sweep lemmas and a round lemma in Lean.')
    elif cls == 't^(1/2)':
        h.append('Width ~ sqrt t: bouncer, or bouncer plus counter. Run the bouncer decider, RepWL, FAR and NGramCPS with history first.')
    elif cls.startswith('between log'):
        h.append('Slow growth between log and t^(1/3): extend the budget, and look at the log fit and at snapshots of the left edge.')
    elif cls == 'near-linear' or cls.startswith('between t^(1/2)'):
        h.append('Fast growth: check for translated-cycler behaviour and for exact laws; then the decider pass.')
    for name, lw in (('left', laws_L), ('right', laws_R)):
        qp = lw.get('quasi_poly') if lw else None
        if qp and qp.get('found'):
            h.append('The %s edge times obey an exact quasi-polynomial law (degree %d, period %d, from m=%d, %d tests): Empirical until proved; the macro-rule is probably decodable.' % (name, qp['degree'], qp['period'], qp['from_m'], qp['tests']))
    if us['rare']:
        h.append('Rare transitions (carries or gates): %s. Build the nearest halting words off-orbit and look for the invariant that excludes them.' % ', '.join('%s x%d' % (r['cell'], r['count']) for r in us['rare']))
    if us['never_used']:
        h.append('Never used within the budget: %s.' % ', '.join(us['never_used']))
    return h


def _snaps(path, keep=4, maxlen=400):
    sn = [json.loads(l) for l in open(path)]
    out = []
    for side in 'LRF':
        ss = [x for x in sn if x['side'] == side]
        if len(ss) > keep:
            idx = sorted({round(i * (len(ss) - 1) / (keep - 1)) for i in range(keep)})
            ss = [ss[i] for i in idx]
        for x in ss:
            r = x['rle']
            if len(r) > maxlen: r = r[:maxlen] + ' ...(truncated)'
            out.append({'side': side, 'n': x['n'], 't': x['t'], 'head': x['head'], 'state': x['state'], 'rle': r})
    return out


def run(mid, budget=1e9, force=False, xcheck_c=True, mdir=None):
    mid = int(mid)
    mdir = mdir or os.path.join(tm.ROOT, 'runs', str(mid))
    if not os.path.exists(os.path.join(mdir, 'm.txt')):
        os.makedirs(mdir, exist_ok=True)
        with open(os.path.join(mdir, 'm.txt'), 'w') as f:
            f.write(tm.from_list(mid) + '\n')
    mfile = os.path.join(mdir, 'm.txt')
    s = tm.validate(open(mfile).read())
    key = tm.sha('|'.join([s, VERSION, '%d' % int(budget), str(xcheck_c)]))
    adir = os.path.join(mdir, 'auto')
    jpath = os.path.join(adir, 'profile.json')
    if not force and os.path.exists(jpath):
        try:
            old = json.load(open(jpath))
            if old.get('key') == key:
                old['cached'] = True
                return old
        except Exception:
            pass
    t0 = time.time()
    exe = _cc('prof.c', os.path.join(CACHE, 'bin', 'prof'))
    odir = os.path.join(CACHE, 'raw', str(mid))
    if os.path.isdir(odir): shutil.rmtree(odir)
    os.makedirs(odir)
    r = subprocess.run([exe, s, str(int(budget)), odir], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit('prof failed: %s' % r.stderr)
    summ = json.load(open(os.path.join(odir, 'summary.json')))
    evL = _events(os.path.join(odir, 'ext_L.txt'))
    evR = _events(os.path.join(odir, 'ext_R.txt'))
    cap_hit = summ['nL'] > summ['evcap'] or summ['nR'] > summ['evcap']
    xc = {'python': _cross_python(s, summ)}
    xc['fast_c'] = _cross_fast(s, summ, mfile) if xcheck_c else {'skipped': True}
    agree = xc['python']['ok'] and (xc['fast_c'].get('ok', True))
    g = growth(summ, evL, evR)
    lL = laws.analyse(evL); lR = laws.analyse(evR)
    us = usage_report(summ)
    out = {
        'version': VERSION, 'key': key, 'id': mid, 'string': s, 'budget': int(budget),
        'result': {k: summ[k] for k in ('steps', 'halted', 'overflow', 'state', 'head', 'mn', 'mx', 'nz', 'nL', 'nR')},
        'halt': summ.get('halt'),
        'verdict': ('HALTS at step %d' % summ['halt']['steps']) if summ['halted'] and agree else
                   ('halted in prof but simulators DISAGREE' if summ['halted'] else
                    'no halt within %d steps (unknown, not a proof)' % summ['steps']),
        'simulators_agree': agree,
        'cross_check': xc,
        'events_capped': cap_hit,
        'growth': g,
        'laws': {'left': lL, 'right': lR},
        'usage': us,
        'snapshots': _snaps(os.path.join(odir, 'snaps.jsonl')),
        'hints': hints(summ, g, lL, lR, us),
        'secs_sim': summ['secs'], 'secs_total': round(time.time() - t0, 2),
    }
    os.makedirs(adir, exist_ok=True)
    json.dump(out, open(jpath, 'w'), indent=1, sort_keys=True, default=str)
    return out


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('id', type=int); ap.add_argument('--budget', type=float, default=1e9)
    ap.add_argument('--force', action='store_true'); ap.add_argument('--no-c-check', action='store_true')
    a = ap.parse_args()
    o = run(a.id, a.budget, a.force, not a.no_c_check)
    print(o['verdict'], '| growth:', o['growth'].get('class'), '| agree:', o['simulators_agree'])
