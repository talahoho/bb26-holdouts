#!/usr/bin/env python3
"""Results registry: one record per machine (machines/<id>/result.json), validated, summarised in RESULTS.md, and fed by the deciders.

usage: registry.py validate [--only ID] [--check-built]   exit 1 on any error (also run by tests/run.py)
       registry.py build                                   regenerate RESULTS.md from the records (never edit RESULTS.md by hand)
       registry.py sync ID | --all                         merge machines/<id>/auto/stage2.json into result.json (decide.py calls this)

Schema and rules: docs/RESULT_SCHEMA.md.  The point of the checks is that a label cannot drift away from its evidence:
Proved needs a compiled Lean file whose `delta` equals the machine string, or a certificate re-checked right here, or is
explicitly marked `lean-missing` (claimed in the old project notes, source not available, NOT reproducible).
"""
import os, re, sys, json, gzip, glob, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'deciders'))
import tm, certcheck, checkers, leancheck

ROOT = tm.ROOT
STATUS = ['Proved', 'Conditional', 'Partial formal', 'Empirical', 'Bounded', 'Halts', 'Profile only']
BASIS = ['lean', 'lean-missing', 'certificate', 'simulation', 'none']
KINDS = ['theorem', 'exact-law', 'observation', 'negative']
RESULTS = os.path.join(ROOT, 'RESULTS.md')


def mdir(mid): return os.path.join(ROOT, 'machines', str(mid))
def rpath(mid): return os.path.join(mdir(mid), 'result.json')


def load_all(only=None):
    out = {}
    for p in sorted(glob.glob(os.path.join(ROOT, 'machines', '*', 'result.json'))):
        mid = int(os.path.basename(os.path.dirname(p)))
        if only is not None and mid != only: continue
        out[mid] = json.load(open(p))
    return out


def _load_cert(path):
    return json.load(gzip.open(path, 'rt') if path.endswith('.gz') else open(path))


def validate_one(mid, r):
    E = []
    def e(m): E.append('%d: %s' % (mid, m))
    for k in ('id', 'string', 'origin', 'status', 'basis', 'summary', 'class', 'facts', 'open', 'reproduce'):
        if k not in r: e('missing field %r' % k)
    if E: return E
    if r['id'] != mid: e('id %r does not match the folder' % r['id'])
    if r['status'] not in STATUS: e('status %r not in %s' % (r['status'], STATUS))
    if r['basis'] not in BASIS: e('basis %r not in %s' % (r['basis'], BASIS))
    try:
        tm.validate(r['string'])
    except ValueError as ex:
        e(str(ex)); return E
    if r['origin'] == 'slice':
        try:
            if tm.from_list(mid) != r['string']: e('string differs from the list line')
        except KeyError:
            e('origin slice but id not in the list')
    elif r['origin'] != 'full-list': e('origin must be slice or full-list')
    mt = os.path.join(mdir(mid), 'm.txt')
    if not os.path.exists(mt): e('m.txt missing')
    elif open(mt).read().strip() != r['string']: e('m.txt differs from the record string')
    for f in r['facts']:
        for k in ('claim', 'kind', 'support', 'proved'):
            if k not in f: e('fact missing %r: %s' % (k, str(f)[:60]))
        if f.get('kind') not in KINDS: e('fact kind %r' % f.get('kind'))
        if f.get('proved') and r['basis'] not in ('lean', 'lean-missing', 'certificate'): e('fact marked proved without a proof basis: %s' % f['claim'][:60])
    st, ba = r['status'], r['basis']
    if st == 'Proved' and ba not in ('lean', 'lean-missing', 'certificate'): e('Proved needs basis lean, certificate or lean-missing')
    if st != 'Proved' and not r['open'].strip(): e('open must say what is not done')
    if st == 'Halts' and not (r.get('runs') or {}).get('halted'): e('Halts but runs.halted is not true')
    if st in ('Empirical', 'Profile only', 'Bounded') and ba != 'none': e('%s must have basis none' % st)
    if ba in ('lean', 'lean-missing') and ba == 'lean' and 'lean' not in r: e('basis lean needs a lean block')
    if 'lean' in r:
        L = r['lean']; fp = os.path.join(mdir(mid), L['file'])
        if not os.path.exists(fp): e('lean file %s missing' % L['file'])
        else:
            ok, msg = leancheck.check(fp, r['string'])
            if not ok: e('lean file: ' + msg)
            src = open(fp).read()
            if ('theorem ' + L['theorem']) not in src and ('theorem %s' % L['theorem']) not in src: e('lean theorem %s not found' % L['theorem'])
            code = re.sub(r'/-.*?-/|--[^\n]*', '', src, flags=re.S)
            if 'native_decide' in code and not L.get('native_decide'): e('native_decide is used but not declared')
            if L.get('native_decide') and 'native_decide' not in code: e('native_decide declared but not used')
            if st == 'Proved' and ba == 'lean' and L.get('native_decide'): e('Proved but the Lean proof uses native_decide')
    for rp in r['reproduce']:
        if 'cmd' not in rp or 'verified' not in rp: e('reproduce entry needs cmd and verified')
    s2p = os.path.join(mdir(mid), 'auto', 'stage2.json')
    if os.path.exists(s2p):
        s2 = json.load(open(s2p))
        if s2.get('string') != r['string']: e('stage2.json belongs to a different string')
        s1p = os.path.join(mdir(mid), 'auto', 'stage1.json')
        halted = os.path.exists(s1p) and json.load(open(s1p)).get('result', {}).get('halted')
        if s2.get('verdict') == 'Proved':
            if halted: e('SOUNDNESS: stage 1 saw a halt but stage 2 says Proved')
            cf = os.path.join(mdir(mid), 'auto', s2.get('cert_file', 'cert_ngram_cps.json.gz'))
            if not os.path.exists(cf): e('stage2 Proved but certificate file missing')
            else:
                ok, msg, _, _ = checkers.check(r['string'], _load_cert(cf))
                if not ok: e('certificate rejected by its checker: ' + msg)
        if ba == 'certificate' and s2.get('verdict') != 'Proved': e('basis certificate but stage2.json is not Proved')
    elif ba == 'certificate': e('basis certificate but no auto/stage2.json')
    return E


def validate(only=None, check_built=False):
    recs = load_all(only)
    errs = []
    for mid, r in recs.items():
        errs += validate_one(mid, r)
    if check_built and only is None:
        if not os.path.exists(RESULTS) or open(RESULTS).read() != render(recs):
            errs.append('RESULTS.md is stale: run python3 tools/registry.py build')
    return recs, errs


# ---------------------------------------------------------------- RESULTS.md
def _std():
    p = os.path.join(ROOT, 'data', 'std_classes.json')
    return {m['idx']: m for m in json.load(open(p))['machines']} if os.path.exists(p) else {}


def _scan_lines():
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, 'list', 'slice_decide_*.tsv'))):
        rows = [l.split('\t') for l in open(p).read().split('\n')[1:] if l.strip()]
        from collections import Counter
        c = Counter(x[1] for x in rows)
        out.append('* `%s`: %d machines, %s' % (os.path.relpath(p, ROOT), len(rows), ', '.join('%d %s' % (v, k) for k, v in sorted(c.items(), key=lambda kv: -kv[1]))))
    return out


def _first(s, n=260):
    s = s.replace('|', '/')
    if len(s) <= n: return s
    cut = s[:n].rsplit(' ', 1)[0]
    return cut + ' ...'


def render(recs):
    std = _std()
    L = ['# Results', '', 'Generated by `python3 tools/registry.py build` from `machines/<id>/result.json`; do not edit. Schema: `docs/RESULT_SCHEMA.md`. Status labels: `README.md`.', '']
    from collections import Counter
    c = Counter(r['status'] for r in recs.values())
    L.append('**%d machines recorded.** %s.' % (len(recs), ', '.join('%d %s' % (c[s], s) for s in STATUS if c[s])))
    L.append('')
    L.append('Only rows marked **verified here** can be re-derived from this repository (a Lean file compiled with Lean 4.15.0 whose `delta` equals the list string, or a certificate re-checked by `certcheck`). **Unverifiable** means the label was carried over from the earlier project notes and its Lean source is not available.')
    L.append('')
    L.append('| id | status | evidence | class | standard class | what is established |')
    L.append('|---|---|---|---|---|---|')
    for mid in sorted(recs):
        r = recs[mid]
        ba = r['basis']
        ev = {'lean': 'Lean file, **verified here**' if r['status'] == 'Proved' else 'Lean file (conditional / bounded)', 'certificate': 'certificate, **verified here**',
              'lean-missing': '**Unverifiable**: Lean source not stored', 'simulation': 'simulators agree', 'none': 'runs only'}[ba]
        s = std.get(mid)
        sc = ('%s (%s)' % (s['std_class'], s['basis'])) if s else ''
        link = '[%d](machines/%d/NOTES.md)' % (mid, mid) if os.path.exists(os.path.join(mdir(mid), 'NOTES.md')) else str(mid)
        L.append('| %s | %s | %s | %s | %s | %s |' % (link, r['status'], ev, r['class'].replace('|', '/'), sc, _first(r['summary'])))
    L.append('')
    scans = _scan_lines()
    if scans:
        L.append('## Decider scans of the whole list')
        L.append('')
        L += scans
        L.append('')
    L.append('## Where each machine\'s files are')
    L.append('')
    L.append('`machines/<id>/`: `result.json` (record), `NOTES.md` (findings), `m.txt` (copied from the list), `proof/` (Lean, when it exists), `scripts/` (checks that back a stated fact), `auto/` (generated by the pipeline; only small files are committed).')
    L.append('')
    return '\n'.join(L)


def build():
    recs = load_all()
    open(RESULTS, 'w').write(render(recs))
    return len(recs)


# ---------------------------------------------------------------- decider output -> record
def sync(mid):
    s2p = os.path.join(mdir(mid), 'auto', 'stage2.json')
    if not os.path.exists(s2p): return 'no stage2.json'
    s2 = json.load(open(s2p))
    string = s2['string']
    verdict = s2['verdict']
    s1p = os.path.join(mdir(mid), 'auto', 'stage1.json')
    halted = os.path.exists(s1p) and json.load(open(s1p)).get('result', {}).get('halted')
    if halted and verdict != 'Undecided': raise RuntimeError('SOUNDNESS ALERT: stage 1 saw a halt for %s' % mid)
    rp = rpath(mid)
    today = datetime.date.today().isoformat()
    if os.path.exists(rp):
        r = json.load(open(rp))
        if r['string'] != string: raise RuntimeError('record and stage2.json disagree on the machine string')
        created = False
    elif verdict == 'Undecided':
        return 'undecided, no record to update'
    else:
        r = {'id': mid, 'string': string, 'origin': 'slice', 'status': 'Profile only', 'basis': 'none', 'summary': '', 'class': 'not yet analysed (decider result only)',
             'facts': [], 'reproduce': [], 'open': 'Behaviour extraction (stage 3) not done: no rule, law or Lean proof of the behaviour.', 'source_docs': []}
        open(os.path.join(mdir(mid), 'm.txt'), 'w').write(string + '\n')
        created = True
    attempts = s2.get('attempts', [])
    last = attempts[-1] if attempts else {}
    blk = {'verdict': verdict, 'tier': s2.get('tier'), 'attempts': len(attempts), 'secs': s2.get('secs'), 'date': today, 'version': s2.get('version')}
    msg = []
    if verdict == 'Proved':
        cf = os.path.join(mdir(mid), 'auto', s2.get('cert_file', 'cert_ngram_cps.json.gz'))
        cert = _load_cert(cf)
        ok, cmsg, st, cver = checkers.check(string, cert)
        if not ok: raise RuntimeError('SOUNDNESS ALERT: stored certificate rejected: ' + cmsg)
        blk.update({'decider': last.get('decider'), 'params': last.get('params'), 'cert_file': 'auto/' + os.path.basename(cf), 'checked_by': cver})
        claim = 'Never halts: %s certificate accepted by its independent checker (%s)' % (checkers.describe(cert), checkers.CHECKER_FILE[cert['kind']])
        if not any(f['claim'] == claim for f in r['facts']):
            r['facts'].append({'claim': claim, 'kind': 'theorem', 'support': 'certificate re-checked by %s; independent code but same author as the search; not a Lean proof' % cver, 'proved': True})
        if r['status'] != 'Proved' or r['basis'] in ('none', 'lean-missing'):
            r.setdefault('status_history', []).append({'date': today, 'from': '%s/%s' % (r['status'], r['basis']), 'to': 'Proved/certificate', 'why': 'stage 2 certificate verified'})
            r['status'] = 'Proved'
            r['basis'] = 'certificate'   # reached only when the record was not Proved (e.g. a conditional Lean result): the proof now rests on the certificate
            msg.append('upgraded to Proved')
        if created:
            r['summary'] = s2.get('text', '')
    elif verdict.startswith('Claimed'):
        blk.update({'decider': (s2.get('attempts') or [{}])[-1].get('decider'), 'note': 'external claim, not verified; does not change the status'})
        if created:
            r['summary'] = s2.get('text', '')
    else:
        blk['note'] = 'ladder exhausted; says nothing about the machine'
    r.setdefault('deciders', {})[s2.get('tier', 'quick')] = blk
    json.dump(r, open(rp, 'w'), indent=1)
    return ('created ' if created else 'updated ') + 'machines/%s/result.json %s' % (mid, '; '.join(msg))


def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == 'validate':
        only = int(a[a.index('--only') + 1]) if '--only' in a else None
        recs, errs = validate(only, '--check-built' in a)
        for x in errs: print('ERROR', x)
        print('%d records, %d errors' % (len(recs), len(errs)))
        sys.exit(1 if errs else 0)
    if a[0] == 'build':
        print('RESULTS.md written for %d machines' % build())
    elif a[0] == 'sync':
        if a[1] == '--all':
            for p in sorted(glob.glob(os.path.join(ROOT, 'machines', '*', 'auto', 'stage2.json'))):
                m = int(os.path.basename(os.path.dirname(os.path.dirname(p))))
                print(m, sync(m))
        else:
            print(sync(int(a[1])))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
