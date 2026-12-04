#!/usr/bin/env python3
"""Tests for the results registry and the decider contract machinery (stage 3).  Imported by tests/run.py or run directly.

1. every record validates and RESULTS.md is up to date
2. the validator catches tampering: wrong string, Proved without a proof basis, mutated Lean delta, undeclared native_decide
3. the decider contract catches a bad plug-in: an unsound decider that 'proves' everything, one without controls
4. registry.sync: a verified certificate creates / upgrades a record; a stage 1 halt blocks it; an Undecided run creates nothing
"""
import os, sys, json, copy, shutil, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ('../tools', '../tools/deciders', '.'):
    sys.path.insert(0, os.path.join(HERE, sub))
import tm, registry, leancheck, plugins, certcheck
import deciders_contract


def registry_tests(check):
    recs, errs = registry.validate(check_built=True)
    check('registry: all %d records validate and RESULTS.md is current' % len(recs), not errs, str(errs[:3]))
    check('registry: all 26 analysed machines (1, 188190, 500000..500023) and 500127 have a record', {1, 188190, 500127} | set(range(500000, 500024)) <= set(recs))
    check('registry: Proved records with basis lean = 5 compiled proofs (500009, 500014, 500015, 500019, 500020)',
          sorted(i for i, r in recs.items() if r['status'] == 'Proved' and r['basis'] == 'lean') == [500009, 500014, 500015, 500019, 500020])
    r14 = recs[500014]
    def errs_of(r): return registry.validate_one(500014, r)
    bad = copy.deepcopy(r14); bad['string'] = bad['string'].replace('5RA', '5RB', 1)
    check('registry: validator rejects a changed machine string', errs_of(bad))
    bad = copy.deepcopy(r14); bad['basis'] = 'none'
    check('registry: validator rejects Proved without a proof basis', errs_of(bad))
    bad = copy.deepcopy(r14); bad['status'] = 'Magic'
    check('registry: validator rejects an unknown status', errs_of(bad))
    bad = copy.deepcopy(r14); bad['lean']['native_decide'] = True
    check('registry: validator rejects a Proved record that declares native_decide', errs_of(bad))
    bad = copy.deepcopy(recs[500011]); bad['lean']['native_decide'] = False
    check('registry: validator rejects undeclared native_decide (500011)', registry.validate_one(500011, bad))
    bad = copy.deepcopy(recs[500013]); bad['runs']['halted'] = False
    check('registry: validator rejects Halts without runs.halted', registry.validate_one(500013, bad))
    # Lean delta mutation
    src = open(os.path.join(tm.ROOT, 'machines/500014/proof/BB26_500014.lean')).read()
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'm.lean'); open(p, 'w').write(src.replace('| .A, 0 => some (1, .R, .B)', '| .A, 0 => some (1, .R, .A)', 1))
        check('leancheck: a mutated delta is rejected', not leancheck.check(p, tm.from_list(500014))[0])
        open(p, 'w').write(src.replace('theorem never_halts', 'theorem never_halts_x sorry', 1) + '\ntheorem t : True := sorry\n')
        check('leancheck: sorry is rejected', not leancheck.check(p, tm.from_list(500014))[0])
    check('leancheck: all stored proofs match their machine strings',
          all(leancheck.check(os.path.join(tm.ROOT, 'machines/%d/proof/BB26_%d.lean' % (i, i)), tm.from_list(i))[0] for i in (500009, 500011, 500012, 500013, 500014, 500015, 500019, 500020)))

    # --- decider contract catches bad plug-ins
    class Unsound(plugins.Decider):
        name = 'unsound'; version = 'x'; kind = 'claim'
        def run(self, string, **kw): return {'result': 'CLAIMED_NONHALT'}
        def selftests(self): return [plugins.Case('p', plugins.RIGHT_MOVER, {}, 'prove'), plugins.Case('n', plugins.HALT_AFTER_TWO, {}, 'not_prove')]
    class NoControls(plugins.Decider):
        name = 'nocontrols'; version = 'x'; kind = 'claim'
        def run(self, string, **kw): return {'result': 'INCONCLUSIVE'}
        def selftests(self): return [plugins.Case('p', plugins.RIGHT_MOVER, {}, 'prove')]
    class SloppyChecker(plugins.NGram):
        name = 'sloppy'
        def check(self, string, cert): return True, 'accepts everything'
    outcomes = {}
    for cls in (Unsound, NoControls, SloppyChecker):
        plugins.REGISTRY[cls.name] = cls()
        res = []
        try:
            deciders_contract.contract_tests(lambda n, c, d='': res.append(bool(c)), [cls.name])
        finally:
            del plugins.REGISTRY[cls.name]
        outcomes[cls.name] = res.count(False)
    check('contract: an unsound decider (claims everything) is caught', outcomes['unsound'] > 0, str(outcomes))
    check('contract: a decider without a negative control is caught', outcomes['nocontrols'] > 0, str(outcomes))
    check('contract: a checker that accepts everything is caught', outcomes['sloppy'] > 0, str(outcomes))

    # --- sync
    mid = 999998
    d = os.path.join(tm.ROOT, 'machines', str(mid), 'auto')
    s500127 = tm.from_list(500127)
    try:
        os.makedirs(d)
        shutil.copy(os.path.join(tm.ROOT, 'machines/500127/auto/cert_ngram_cps.json.gz'), d)
        s2 = json.load(open(os.path.join(tm.ROOT, 'machines/500127/auto/stage2.json'))); s2['id'] = mid
        json.dump(s2, open(os.path.join(d, 'stage2.json'), 'w'))
        msg = registry.sync(mid)
        r = json.load(open(registry.rpath(mid)))
        check('sync: a verified certificate creates a Proved/certificate record', r['status'] == 'Proved' and r['basis'] == 'certificate' and 'created' in msg, msg)
        r['status'] = 'Empirical'; r['basis'] = 'none'; json.dump(r, open(registry.rpath(mid), 'w'))
        registry.sync(mid)
        r = json.load(open(registry.rpath(mid)))
        check('sync: a verified certificate upgrades an Empirical record and logs why', r['status'] == 'Proved' and r.get('status_history'), str(r.get('status_history')))
        c = json.load(__import__('gzip').open(os.path.join(d, 'cert_ngram_cps.json.gz'), 'rt')); c['n'] += 1
        json.dump(c, __import__('gzip').open(os.path.join(d, 'cert_ngram_cps.json.gz'), 'wt'))
        try:
            registry.sync(mid); raised = False
        except RuntimeError as e:
            raised = 'SOUNDNESS' in str(e)
        check('sync: a certificate the checker rejects raises SOUNDNESS ALERT', raised)
        shutil.copy(os.path.join(tm.ROOT, 'machines/500127/auto/cert_ngram_cps.json.gz'), d)
        json.dump({'result': {'halted': True}}, open(os.path.join(d, 'stage1.json'), 'w'))
        try:
            registry.sync(mid); raised = False
        except RuntimeError as e:
            raised = 'SOUNDNESS' in str(e)
        check('sync: a stage 1 halt blocks a non-halting verdict', raised)
        s2['verdict'] = 'Undecided'; os.remove(os.path.join(d, 'stage1.json')); os.remove(registry.rpath(mid))
        json.dump(s2, open(os.path.join(d, 'stage2.json'), 'w'))
        check('sync: an undecided run creates no record', 'no record' in registry.sync(mid) and not os.path.exists(registry.rpath(mid)))
    finally:
        shutil.rmtree(os.path.join(tm.ROOT, 'machines', str(mid)), ignore_errors=True)


if __name__ == '__main__':
    res = []
    def check(name, cond, detail=''):
        res.append(bool(cond)); print('%s  %s %s' % ('PASS' if cond else 'FAIL', name, ('- ' + detail) if (detail and not cond) else '')); sys.stdout.flush()
    registry_tests(check)
    deciders_contract.contract_tests(check)
    print('\n%d checks, %d failed' % (len(res), res.count(False)))
    sys.exit(1 if False in res else 0)
