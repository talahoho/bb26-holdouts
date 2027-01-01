#!/usr/bin/env python3
"""All tests.  usage: tests/run.py [--slow]     (more than 10 minutes without --slow: run it in the background)

data      the list, halters, proof lists and status table agree with each other
profile   simulators agree and an exact edge law is recovered on a control machine
others    decider soundness, certificate checkers (accept / reject corrupted), engines against plain simulation
--slow    also the larger halting counts
"""
import os, sys, gzip, glob, zipfile, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools')); sys.path.insert(0, os.path.join(HERE, '..', 'tools', 'deciders')); sys.path.insert(0, HERE)
import tm, profile, controls

DATA = os.path.join(HERE, '..', 'data')
results = []


def check(name, cond, detail=''):
    results.append((name, bool(cond), detail))
    print('%s  %s %s' % ('PASS' if cond else 'FAIL', name, ('- ' + detail) if (detail and not cond) else ''))
    sys.stdout.flush()


def data_tests():
    L = tm.read_list()
    check('data: 389,503 distinct well-formed machines', len(L) == 389503 and len(set(L)) == len(L), str(len(L)))
    halters = [l.split() for l in open(os.path.join(DATA, 'halters.txt')).read().splitlines()[1:]]
    check('data: halter ids and codes match the list', all(L[int(i) - 1] == c for i, c, _ in halters))
    cert = [l.split('\t') for l in open(os.path.join(DATA, 'halters_certified.tsv')).read().splitlines()[1:]]
    check('data: certified halter ids and codes match the list, none also in halters.txt', all(L[int(q[0]) - 1] == q[1] for q in cert) and not {q[1] for q in cert} & {h[1] for h in halters})
    proved = []
    for fn in glob.glob(os.path.join(DATA, 'nonhalting_proved_*.tsv')):
        proved += [l.split('\t') for l in open(fn).read().splitlines()[1:]]
    check('data: proof ids and codes match the list', all(L[int(q[0]) - 1] == q[1] for q in proved))
    P = {q[1] for q in proved}; H = {h[1] for h in halters} | {q[1] for q in cert}
    check('data: no machine is both halting and proved, no duplicates', not (P & H) and len(P) == len(proved) and len(H) == len(halters) + len(cert))
    import multi_undefined_halters as mu
    miss, bad = mu.problems()
    check('data: every halter with >= 2 undefined transitions is in halters_multi_undefined.tsv, with a valid halt cell', not miss and not bad, str(miss[:3] + bad[:3]))
    check('data: one central multi-undefined file only', [os.path.basename(f) for f in glob.glob(os.path.join(DATA, 'halters_multi_undefined*'))] == ['halters_multi_undefined.tsv'])
    st = [l.rstrip('\n').split('\t') for l in gzip.open(os.path.join(DATA, 'machine_status_389503.tsv.gz'), 'rt')][1:]
    got = {k: {q[1] for q in st if q[2] == k} for k in ('HALTS', 'NONHALT_PROVED', 'UNDECIDED')}
    check('data: status table equals halters / proofs / the rest', got['HALTS'] == H and got['NONHALT_PROVED'] == P and len(got['UNDECIDED']) == len(L) - len(H) - len(P))
    und = [l.split() for l in gzip.open(os.path.join(DATA, 'undecided_current.txt.gz'), 'rt')]
    check('data: undecided list equals the status table', {c for _, c in und} == got['UNDECIDED'] and len(und) == len(got['UNDECIDED']))
    import checkers, json
    for fn in glob.glob(os.path.join(DATA, 'certificates', '*.json.gz')):
        mid = int(os.path.basename(fn).split('_')[-1].split('.')[0])
        check('data: certificate %s is accepted' % os.path.basename(fn), checkers.check(L[mid - 1], json.load(gzip.open(fn, 'rt')))[0])


def profile_tests():
    d = os.path.join(profile.CACHE, 'test', 'cubic')
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'm.txt'), 'w').write(controls.CUBIC_A + '\n')
    o = profile.run(0, 3e8, mdir=d)
    check('profile: simulators agree', o['simulators_agree'])
    qr = o['laws']['right']['quasi_poly']
    check('profile: right edge law T(m) = 2m^3 + 3m - 4 recovered', qr.get('found') and qr['formula'] == 'T(m) = 2m^3 + 3m - 4' and qr['from_m'] == 1, str(qr)[:200])
    check('profile: width class t^(1/3)', o['growth']['class'] == 't^(1/3)', str(o['growth'].get('width_exponent_last5')))


def group(module, func):
    def g():
        getattr(__import__(module), func)(check)
    g.__name__ = func
    return g


GROUPS = [data_tests, profile_tests] + [group(m, f) for m, f in (
    ('ladder_test', 'ladder_tests'), ('proofdeciders_test', 'proofdecider_tests'), ('bouncer_test', 'bouncer_tests'), ('ruleset_test', 'ruleset_tests'),
    ('wfar_test', 'wfar_tests'), ('repwl3_test', 'repwl3_tests'), ('blockdfa_test', 'blockdfa_tests'), ('repwlmod_test', 'repwlmod_tests'),
    ('ctl_test', 'ctl_tests'), ('bcps_h_test', 'bcps_h_tests'), ('backward_test', 'backward_tests'), ('deciders_contract', 'contract_tests'),
    ('engines_test', 'engines3_tests'), ('rwlacc_test', 'rwlacc_tests'), ('bmm_test', 'bmm_tests'), ('cyclers_test', 'cyclers_tests'), ('hlw_test', 'hlw_tests'), ('fast2_test', 'fast2_tests'), ('cascr_test', 'cascr_tests'), ('bmmc_test', 'bmmc_tests'), ('bdfa_test', 'bdfa_tests'), ('bdfa2_test', 'bdfa2_tests'), ('bdfa3_test', 'bdfa3_tests'), ('bdfa4_test', 'bdfa4_tests'), ('bdfa5_test', 'bdfa5_tests'), ('bdfa6_test', 'bdfa6_tests'), ('ind_test', 'ind_tests'))]


if __name__ == '__main__':
    groups = GROUPS + ([group('engines_test', 'engines3_slow')] if '--slow' in sys.argv else [])
    for g in groups:
        try:
            g()
        except Exception:
            traceback.print_exc()
            check('%s ran without exception' % g.__name__, False)
    bad = [r for r in results if not r[1]]
    print('\n%d checks, %d failed' % (len(results), len(bad)))
    sys.exit(1 if bad else 0)
