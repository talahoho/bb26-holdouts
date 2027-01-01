#!/usr/bin/env python3
"""Run the decider ladder on ONE machine.

usage: decide.py <line number in data/holdouts_389503.txt.gz> [--tier quick|standard|deep|...] [--no-external] [--force]
       decide.py --string S [...]

Runs a ladder of deciders from cheap to expensive and stops at the first verified proof.  A proof counts only when its
certificate is accepted by the independent checker; external deciders (Ligocki's) only give claims.  With a line number the
result goes to runs/<id>/auto/ (decide.json, decide.md, cert_*.json.gz).  Attempts are cached in .cache/decide/.
A failure of the ladder proves nothing.  If a halt was recorded for the machine (runs/<id>/auto/profile.json, written by
profile.py), any non-halting claim raises SOUNDNESS ALERT.  Whole-list work belongs in sweeps/.
"""
import os, sys, json, gzip, time, hashlib, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'deciders'))
import tm, ngram_cps, certcheck, checkers, external, plugins

VERSION = 'decide-1'
CACHE = os.path.join(tm.ROOT, '.cache', 'decide')

# (name, kwargs).  Ordered by expected cost.  secs / max_ctx are per attempt.
def _ng(n, hist=0, lru=False, secs=20, max_ctx=200_000):
    return ('ngram', dict(n=n, hist=hist, lru=lru, secs=secs, max_ctx=max_ctx))

def _cps(**kw):
    return ('ligocki_cps', kw)

def _rw(b, Lmax, m, secs=10, max_configs=20_000, max_half=40):
    return ('repwl', dict(b=b, Lmax=Lmax, m=m, secs=secs, max_configs=max_configs, max_half=max_half))

def _bc(b, n, secs=10, max_ctx=100_000):
    return ('block_cps', dict(b=b, n=n, secs=secs, max_ctx=max_ctx))

def _far(d, shared=False, det=False, conflicts=20_000):
    return ('far', dict(d=d, shared=shared, det=det, conflicts=conflicts))

def _bn(budget=300_000, secs=30.0):
    return ('bouncer', dict(budget=budget, secs=secs))

def _rs(budget=300_000, secs=40.0):
    return ('ruleset', dict(budget=budget, secs=secs))

def _r3(b, T, secs=10.0, max_configs=50_000, max_half=60):
    return ('repwl3', dict(b=b, T=T, secs=secs, max_configs=max_configs, max_half=max_half))

def _rm(b, T, m, secs=3.0, max_configs=30_000, max_half=60):
    return ('repwlmod', dict(b=b, T=T, m=m, secs=secs, max_configs=max_configs, max_half=max_half))

def _bd(b, mnc, mod, len1, len2, max_states=40_000, max_tuples=60_000, secs=3.0):
    return ('blockdfa', dict(b=b, mnc=mnc, mod=mod, len1=len1, len2=len2, max_states=max_states, max_tuples=max_tuples, secs=secs))

def _bw(k, secs=20.0, max_patterns=1_000_000):
    return ('backward', dict(k=k, secs=secs, max_patterns=max_patterns))

def _wf(n, wpairs=1, mem=0, nodes=20_000_000, secs=300.0):
    return ('wfar', dict(n=n, wpairs=wpairs, mem=mem, nodes=nodes, secs=secs))

def _bh(b, n, hist, lru=False, secs=15.0, max_ctx=200_000):
    return ('bcps_h', dict(b=b, n=n, hist=hist, lru=lru, secs=secs, max_ctx=max_ctx))

def _ct(b, offset, cutoff, max_blocks=20_000, secs=20.0):
    return ('ctl', dict(b=b, offset=offset, cutoff=cutoff, max_blocks=max_blocks, secs=secs))

def _ctl(kind, cutoff, block, offset, secs=60):
    return ('ligocki_ctl', dict(kind=kind, cutoff=cutoff, block_size=block, offset=offset, secs=secs))

def _lm(config='rec', secs=15):
    return ('ligocki_macro', dict(config=config, secs=secs))

_CTLS = [_ctl(k, c, b, o) for (c, b, o) in ((100, 1, 0), (200, 2, 0), (200, 2, 1)) for k in (1, 2, 3, 4)]

# Named ladders (rungs ordered by expected cost).  What each decider can do: docs/TOOLS.md.
TIERS = {
    'ind': [('ind', {})],
    'quick': [_ng(2), _ng(3), _ng(4), _ng(2, 1), _ng(3, 1), _ng(2, 2), _ng(2, 12, True), _ng(3, 2), _ng(3, 12, True),
              _far(2), _far(3), _bc(2, 3), _rw(1, 3, 3), _rw(2, 3, 3)],
    'standard': [_ng(2), _ng(3), _ng(4), _ng(5, secs=60, max_ctx=400_000), _ng(2, 1), _ng(3, 1), _ng(2, 2), _ng(2, 12, True), _ng(3, 2), _ng(3, 12, True),
                 _far(2), _far(3), _far(4, conflicts=50_000), _far(5, conflicts=50_000), _far(5, shared=True, conflicts=50_000),
                 _bc(2, 3), _bc(3, 3), _bc(4, 3), _bc(5, 2), _rw(1, 3, 3), _rw(2, 3, 3), _rw(3, 4, 3), _rw(4, 3, 3),
                 _ng(4, 1, secs=60, max_ctx=400_000), _ng(4, 12, True, secs=60, max_ctx=400_000), _ng(3, 3), _ng(5, 1, secs=120, max_ctx=800_000),
                 _cps(max_block=6, secs=60), _cps(max_block=6, lru=True, secs=120), _cps(max_block=4, fixed_history=2, secs=120), _bn(), _rs(), _wf(12, 1, 1)] + _CTLS,
    'bouncer': [_bn(300_000, 30.0), _bn(1_500_000, 120.0)],
    'ruleset': [_rs(300_000, 40.0), _rs(1_500_000, 120.0)],
    'wfar': [_wf(10, 1, 0), _wf(12, 1, 0), _wf(12, 1, 1), _wf(14, 1, 0), _wf(10, 2, 0)],
    'repwl3': [_r3(1, 2), _r3(1, 3), _r3(2, 2), _r3(2, 3), _r3(3, 3), _r3(4, 3), _r3(6, 3), _r3(8, 3), _r3(12, 3), _r3(16, 3), _r3(24, 2, max_configs=60_000, max_half=200),
               _r3(32, 2, max_configs=60_000, max_half=200), _r3(48, 2, max_configs=60_000, max_half=200), _r3(64, 2, max_configs=60_000, max_half=200),
               _r3(111, 2, max_configs=60_000, max_half=200), _r3(111, 3, max_configs=60_000, max_half=200), _r3(222, 2, max_configs=60_000, max_half=200)],
    'blockdfa': [_bd(b, mnc, mod, l1, l2) for b in (1, 2, 4, 6, 8, 12) for (mnc, mod) in ((2, 1), (2, 2), (3, 2), (2, 3)) for (l1, l2) in ((2, 1), (3, 1), (8, 0))],
    'rwlacc': [('rwlacc', dict(bsz=b, bmaxT=3200, secs=10)) for b in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15, 24, 30)],
    'accelk': [('accel_k', dict(b=b, phase=ph, secs=10)) for (b, ph) in ((-10, 0), (-12, 0), (-8, 0), (-6, 0), (6, 0), (12, 6), (16, 8), (20, 0), (4, 2), (8, 4), (-10, 401), (-8, 101))],
    'far6a': [_far(5, conflicts=150_000)],
    'far6b': [_far(5, shared=True, conflicts=150_000), _far(6, conflicts=150_000)],
    'bcps_h': [_bh(b, n, h, lru) for b in (1, 2, 3, 4, 5, 6) for n in (2, 3) for (h, lru) in ((1, False), (2, False), (12, True))],
    'far6c': [_far(5, conflicts=600_000), _far(6, shared=True, conflicts=600_000), _far(6, conflicts=600_000)],
    'bcps_h2': [_bh(b, n, h, lru, secs=30.0, max_ctx=400_000) for b in (6, 7, 8, 10, 12) for n in (2, 3) for (h, lru) in ((1, False), (2, False), (12, True))],
    'bcps_h3': [_bh(b, 3, h, lru, secs=20.0, max_ctx=400_000) for b in (9, 11, 13, 14, 16) for (h, lru) in ((1, False), (12, True))],
    'bcps_h4': [_bh(b, 4, h, lru, secs=30.0, max_ctx=800_000) for b in (3, 4, 5, 6, 8) for (h, lru) in ((1, False), (12, True))],
    'blockdfa3': [_bd(b, mnc, mod, l1, l2, max_states=60_000, max_tuples=100_000, secs=5.0) for b in (3, 5, 10) for (mnc, mod) in ((4, 4), (3, 6), (5, 2)) for (l1, l2) in ((4, 2), (1, 3), (3, 3))],
    'bcps_h5': [_bh(b, 3, h, True, secs=20.0, max_ctx=400_000) for h in (6, 24) for b in (9, 10, 12, 14, 16)] + [_bh(15, 3, 12, True, secs=20.0, max_ctx=400_000)],
    'bcps_h_best': [_bh(9, 3, 12, True, secs=20.0, max_ctx=400_000), _bh(13, 3, 12, True, secs=20.0, max_ctx=400_000), _bh(14, 3, 12, True, secs=20.0, max_ctx=400_000), _bh(3, 4, 1, False, secs=30.0, max_ctx=800_000)],
    'blockdfa2': [_bd(b, mnc, mod, l1, l2, max_states=150_000, max_tuples=400_000, secs=40.0) for b in (12, 16, 24, 32) for (mnc, mod) in ((3, 2), (4, 2), (3, 3)) for (l1, l2) in ((3, 1), (8, 0), (6, 4))],
    'macro': [_lm('rec', 10), _lm('rec_exp', 10), _lm('rec_b8', 10), _lm('rec_nolim', 10)],
    'ctl': [_ct(b, o, c) for b in (1, 2, 3, 4, 6) for o in range(b) for c in (20, 100, 400)],
    'backward': [_bw(k) for k in (1, 2, 3, 4, 5, 6)],
    'repwlmod': [_rm(b, T, m) for b in (1, 2, 3, 4, 6, 8, 12, 16) for T in (2, 3) for m in (2, 3, 4, 6)],
    'block': [_bc(4, 3, secs=20)],
    'far': [_far(2), _far(3), _far(4, conflicts=150_000)],
    'deep': [_ng(n, h, l, secs=600, max_ctx=3_000_000) for n, h, l in ((5, 0, False), (6, 0, False), (4, 2, False), (4, 12, True), (5, 12, True), (6, 1, False))]
            + [_far(d, shared=sh, conflicts=500_000) for d, sh in ((4, False), (5, False), (6, False), (5, True), (6, True))]
            + [_bc(4, 4, secs=300, max_ctx=2_000_000), _bc(5, 3, secs=300, max_ctx=2_000_000), _bc(6, 2, secs=300, max_ctx=2_000_000), _rw(3, 6, 4, secs=300, max_configs=500_000, max_half=80)]
            + [_bn(1_500_000, 300.0)]
            + [_wf(14, 1, 1, secs=900.0), _wf(12, 2, 1, secs=900.0)]
            + [_cps(max_block=10, secs=600), _cps(max_block=10, lru=True, secs=1200), _cps(max_block=8, fixed_history=3, secs=1200)]
            + [_ctl(k, c, b, o, secs=300) for (c, b, o) in ((500, 3, 0), (500, 4, 0), (1000, 4, 1)) for k in (1, 2, 3, 4)],
}


def _gz_dump(obj, path):
    """Deterministic gzip (mtime 0, no file name) so that re-running a decider does not change committed bytes."""
    import io
    with open(path, 'wb') as raw, gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0) as g, io.TextIOWrapper(g, encoding='utf-8') as t:
        json.dump(obj, t)


def _key(string, name, kw):
    d = plugins.REGISTRY[name]
    blob = json.dumps([string, name, kw, d.version, checkers.VERSION], sort_keys=True)
    return hashlib.sha256(blob.encode()).hexdigest()[:24]


def attempt(string, name, kw, force=False):
    """Run one rung through the decider plug-in registry (tools/deciders/plugins.py); cached by string, decider, parameters, versions."""
    if name not in plugins.REGISTRY:
        raise ValueError('unknown decider %r (registered: %s)' % (name, ', '.join(plugins.REGISTRY)))
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, _key(string, name, kw) + '.json.gz')
    if not force and os.path.exists(p):
        d = json.load(gzip.open(p, 'rt')); d['cached'] = True
        return d
    d = plugins.REGISTRY[name].run(string, **kw)
    d['decider'] = name; d['params'] = kw
    json.dump(d, gzip.open(p, 'wt'))
    d['cached'] = False
    return d


def ladder(string, tier='quick', use_external=True, force=False, profile_halted=False, log=None):
    t0 = time.time()
    attempts = []
    verdict = None; cert = None; claim = None
    for name, kw in TIERS[tier]:
        dec = plugins.REGISTRY[name]
        if dec.kind == 'claim' and not use_external:
            continue
        ok, why = dec.available()
        if not ok:
            rec = {'decider': name, 'params': kw, 'result': 'UNAVAILABLE', 'reason': why}
            attempts.append(rec)
            if log: log(rec)
            continue
        d = attempt(string, name, kw, force)
        cert_d = d.pop('cert', None)
        rec = {k: v for k, v in d.items()}
        attempts.append(rec)
        if log: log(rec)
        if d['result'] in ('PROVED_NONHALT', 'CLAIMED_NONHALT') and profile_halted:
            raise RuntimeError('SOUNDNESS ALERT: %s %s says non-halting but the profile saw the machine halt' % (name, kw))
        if d['result'] == 'CERTIFICATE_REJECTED':
            raise RuntimeError('SOUNDNESS ALERT: the search produced a certificate the checker rejects (%s) for %s %s' % (d['check']['msg'], name, kw))
        if d['result'] == 'PROVED_NONHALT':
            verdict = 'Proved'; cert = cert_d
            break
        if d['result'] == 'CLAIMED_NONHALT' and claim is None:
            claim = rec
    if verdict is None:
        verdict = 'Claimed (external, unverified)' if claim else 'Undecided'
    return {'verdict': verdict, 'attempts': attempts, 'claim': claim, 'cert': cert, 'secs': round(time.time() - t0, 2)}


def describe(r, tier):
    if r['verdict'] == 'Proved':
        a = r['attempts'][-1]
        return 'Proved non-halting by %s %s; certificate re-checked independently: %s' % (
            a['decider'], ' '.join('%s=%s' % kv for kv in a['params'].items() if kv[0] not in ('secs', 'max_ctx', 'max_configs', 'max_half', 'conflicts')), a['check']['msg'])
    if r['verdict'].startswith('Claimed'):
        return 'External decider claims non-halting (%s %s). Not verified by our checker, so NOT Proved.' % (r['claim']['decider'], r['claim']['argv'])
    last = r['attempts'][-1] if r['attempts'] else None
    return 'Undecided: %d attempts in tier "%s" (%.1f s), none succeeded. This says nothing about the machine.' % (len(r['attempts']), tier, r['secs'])


def run(mid, tier='quick', use_external=True, force=False, string=None, write=True):
    s = tm.validate(string) if string else tm.from_list(mid)
    mdir = os.path.join(tm.ROOT, 'runs', str(mid))
    s1 = None
    p1 = os.path.join(mdir, 'auto', 'profile.json')
    if os.path.exists(p1):
        s1 = json.load(open(p1))
        if s1.get('string') and s1['string'] != s:
            raise RuntimeError('profile.json belongs to a different machine string')
    halted = bool(s1 and s1.get('result', {}).get('halted'))
    r = ladder(s, tier, use_external, force, halted)
    out = {'id': mid, 'string': s, 'version': VERSION, 'tier': tier, 'verdict': r['verdict'], 'secs': r['secs'], 'attempts': r['attempts'], 'text': describe(r, tier)}
    if write:
        ad = os.path.join(mdir, 'auto'); os.makedirs(ad, exist_ok=True)
        if r['cert'] is not None:
            cf = 'cert_%s.json.gz' % r['cert']['kind']
            _gz_dump(r['cert'], os.path.join(ad, cf))
            out['cert_file'] = cf
        json.dump(out, open(os.path.join(ad, 'decide.json'), 'w'), indent=1)
        with open(os.path.join(ad, 'decide.md'), 'w') as f:
            f.write('# Deciders: machine %s\n\n`%s`\n\n**%s.** %s\n\n| decider | parameters | result | secs |\n|---|---|---|---|\n' % (mid, s, r['verdict'], out['text']))
            for a in r['attempts']:
                pr = ' '.join('%s=%s' % kv for kv in a['params'].items() if kv[0] not in ('secs', 'max_ctx', 'max_configs', 'max_half', 'conflicts'))
                f.write('| %s | %s | %s | %s |\n' % (a['decider'], pr, a['result'], a.get('secs', a.get('reason', ''))))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('id', type=int, nargs='?')
    ap.add_argument('--tier', default='quick', choices=list(TIERS))
    ap.add_argument('--no-external', action='store_true')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--string')
    a = ap.parse_args()
    if a.id is None and not a.string:
        ap.error('a line number or --string is required')
    mid = a.id if a.id is not None else 0
    o = run(mid, a.tier, not a.no_external, a.force, a.string, write=a.string is None)
    print(o['verdict'], '|', o['text'])


if __name__ == '__main__':
    main()
