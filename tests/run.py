#!/usr/bin/env python3
"""Regression tests for stages 0 and 1.  usage: tests/run.py [--slow] [--list]
--slow : also run 500013 (halts after 3,398,524,063 steps; about 1 minute), 500033 (10,708,158,348 steps; about 2 minutes), 500026 and the macro-engine halters of stage 2o/2p (acck, about 10 minutes in all) and the four stage 2q halters (hl2 about 10 s, Cascade 500308 about 3 minutes)
--list : cross-check every machine of the list at 2e6 steps (prof vs Python vs independent C; about 1.5 minutes)
"""
import os, sys, json, tempfile, shutil, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools')); sys.path.insert(0, os.path.join(HERE, '..', 'tools', 'deciders')); sys.path.insert(0, HERE)
import tm, intake, profile, laws
from known import *

results = []


def check(name, cond, detail=''):
    results.append((name, bool(cond), detail))
    print('%s  %s %s' % ('PASS' if cond else 'FAIL', name, ('- ' + detail) if (detail and not cond) else ''))
    sys.stdout.flush()


def prof(mid, budget, **kw):
    """Stage 1 on a scratch folder under .cache/test (the tests never write into machines/)."""
    d = os.path.join(profile.CACHE, 'test', str(mid))
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'm.txt'), 'w').write(tm.from_list(mid) + '\n')
    return profile.run(mid, budget, mdir=d, **kw)


def stage0_tests():
    L = tm.read_list()
    check('list: at least 500 well-formed lines, no duplicates', len(L) >= 500 and len(set(L)) == len(L), 'lines=%d' % len(L))
    check('list: lines 1..24 equal the independent copy', all(L[k - tm.LIST_BASE_ID] == s for k, s in KNOWN_STRINGS.items()),
          str([k for k, s in KNOWN_STRINGS.items() if L[k - tm.LIST_BASE_ID] != s]))
    for bad in ['1RB3RB---0LB5LA5RA_2LA4LB4LA5RA1RB4R', '1RB3RB---0LB5LA5RA_2LA4LB4LA5RA1RB4RC', '', '1RB3RB---0LB5LA5RA_2LA4LB4LA5RA1RB4RB_']:
        try:
            tm.validate(bad); ok = False
        except ValueError:
            ok = True
        check('validate rejects %r' % bad[:20], ok)
    s = KNOWN_STRINGS[500014]
    mir = s.replace('L', 'x').replace('R', 'L').replace('x', 'R')
    perm = {'1': '2', '2': '1'}
    rel = ''.join(perm.get(c, c) if (i % 3 == 0 and c in '12') or (i % 3 == 2 and False) else c for i, c in enumerate(s.replace('_', '')))
    # relabel symbols 3<->4 everywhere a symbol is written (positions 0 mod 3 in each 3-char cell) and the order of the cells read
    def swap_written(string, a, b):
        out = []
        cell = 0
        for ch in string:
            out.append(ch)
        return ''.join(out)
    k0, _ = tm.used_cells_key(s); km, _ = tm.used_cells_key(mir)
    check('canonical key is invariant under mirroring', k0 == km)
    # symbol permutation: relabel nonzero symbols with a permutation applied to writes and to the read slots
    P = {0: 0, 1: 3, 2: 5, 3: 1, 4: 2, 5: 4}
    rows = s.split('_'); newrows = []
    for row in rows:
        cells = [row[3 * v:3 * v + 3] for v in range(6)]
        new = [None] * 6
        for v in range(6):
            c = cells[v]
            c2 = c if c == '---' else str(P[int(c[0])]) + c[1:]
            new[P[v]] = c2
        newrows.append(''.join(new))
    perm_s = '_'.join(newrows)
    kp, _ = tm.used_cells_key(perm_s)
    check('canonical key is invariant under symbol relabelling', k0 == kp, perm_s)
    mut = s.replace('4RB', '3RB', 1) if '4RB' in s else s
    km2, _ = tm.used_cells_key(mut)
    check('canonical key differs for a mutated machine', km2 != k0)
    o = intake.run(500014, write=False)
    check('stage0 500014: halting cell is A2 only', o['static']['halting_cells'] == ['A2'])
    check('stage0 500020: halting cells A2, A3', intake.run(500020, write=False)['static']['halting_cells'] == ['A2', 'A3'])


def law_tests():
    o = prof(500014, 3e8)
    check('500014: simulators agree', o['simulators_agree'])
    qr = o['laws']['right']['quasi_poly']; ql = o['laws']['left']['quasi_poly']
    check('500014: right edge law T(m) = 2m^3 + 3m - 4 (exact, from m=1)', qr.get('found') and qr['formula'] == 'T(m) = 2m^3 + 3m - 4' and qr['from_m'] == 1, str(qr)[:200])
    from fractions import Fraction as F
    def L14(q): return F(q ** 3 + 9 * q * q + 19 * q - 9, 4) if q % 2 else F(q ** 3 + 6 * q * q + 4 * q - 16, 4)
    ok = ql.get('found') and ql['degree'] == 3 and ql['period'] == 2 and ql['from_m'] == 1 and all(
        sum(F(c) * F(m) ** j for j, c in enumerate(ql['polys'][m % 2])) == L14(m) for m in range(1, 400))
    check('500014: left edge law (degree 3, period 2) equals the recorded formula for m = 1..399', ok, str(ql)[:200])
    check('500014: width class t^(1/3)', o['growth']['class'] == 't^(1/3)', str(o['growth'].get('width_exponent_last5')))

    o = prof(500015, 3e8)
    ql = o['laws']['left']['quasi_poly']
    check('500015: left edge law T(q) = 2q^3 - q^2 - 16q + 16 from q=3', ql.get('found') and ql['degree'] == 3 and ql['period'] == 1 and ql['from_m'] == 3 and ql['formula'] == 'T(m) = 2m^3 - m^2 - 16m + 16', str(ql)[:200])

    o = prof(500001, 3e8)
    evL = profile._events(os.path.join(profile.CACHE, 'raw', '500001', 'ext_L.txt'))
    good = all(evL[2 * j] == 3 ** (2 * j + 1) - 2 * j * (2 * j + 1) for j in range(0, 8))
    check('500001: left edge reaches -(2j+1) at 3^(2j+1) - 2j(2j+1), j = 0..7', good, str(evL[:8]))

    o = prof(500012, 3e7)
    evR = profile._events(os.path.join(profile.CACHE, 'raw', '500012', 'ext_R.txt'))
    evL = profile._events(os.path.join(profile.CACHE, 'raw', '500012', 'ext_L.txt'))
    check('500012: first 9 right and 8 left extension times equal the recorded values', evR[:9] == R500012[:9] and evL[:8] == L500012[:8], '%s %s' % (evR[:9], evL[:8]))
    check('laws.recurrence finds the order-5 recurrence on the recorded 500012 right times (weak: 12 events)',
          laws.recurrence(R500012).get('found') and laws.recurrence(R500012)['order'] == 5)

    o = prof(500020, 3e8)
    evR = profile._events(os.path.join(profile.CACHE, 'raw', '500020', 'ext_R.txt'))
    good = all(evR[k - 1] == (2 * 4 ** k - 3 * k - 8) // 3 for k in range(3, len(evR) + 1))
    check('500020: right edge reaches k at (2*4^k - 3k - 8)/3 for k >= 3 (%d events)' % len(evR), good and len(evR) >= 10, str(evR))
    check('500020: width stays below 40 at 3e8 steps', o['growth']['width_last'] < 40)

    o = prof(500018, 3e8)
    check('500018: left edge frozen at -2', o['result']['mn'] == -2 and o['growth']['left_frozen'], str(o['result']))

    o = prof(500022, 3e8)
    e = o['growth']['width_exponent_last5']
    check('500022: width exponent about 1/2', 0.45 < e < 0.55, str(e))
    o = prof(500021, 3e8)
    e = o['growth']['width_exponent_last5']
    check('500021: width exponent about 1/3', 0.30 < e < 0.37, str(e))


def negative_tests():
    s = KNOWN_STRINGS[500014]
    mut = s.replace('4LB', '3LB', 1)
    assert mut != s
    d = os.path.join(profile.CACHE, 'mutant'); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    open(os.path.join(d, 'm.txt'), 'w').write(mut + '\n')
    o = profile.run(999999, 3e8, force=True, mdir=d)
    qr = o['laws']['right']['quasi_poly']
    check('mutant of 500014: the 500014 right-edge law is NOT reproduced', not (qr.get('found') and qr['formula'] == 'T(m) = 2m^3 + 3m - 4'), o['verdict'] + ' ' + str(qr.get('formula')))
    check('mutant of 500014: simulators still agree with each other', o['simulators_agree'])


def slow_tests():
    o = prof(500013, 4e9)
    h = o.get('halt') or {}
    check('500013 halts after exactly 3,398,524,063 steps (state B, head 34,783, span -213..51,443, 41,897 non-zero)',
          o['result']['halted'] and h.get('steps') == 3398524063 and h.get('head') == 34783 and o['result']['mn'] == -213 and o['result']['mx'] == 51443 and o['result']['nz'] == 41897, str(o['result']) + str(h))
    check('500013: simulators agree', o['simulators_agree'], str(o['cross_check']))
    o = prof(500033, 1.2e10)
    h = o.get('halt') or {}
    check('500033 halts after exactly 10,708,158,348 steps (state A, head -1,190, span -1,200..7,034, 8,233 non-zero)',
          o['result']['halted'] and h.get('steps') == 10708158348 and h.get('head') == -1190 and o['result']['mn'] == -1200 and o['result']['mx'] == 7034 and o['result']['nz'] == 8233, str(o['result']) + str(h))
    check('500033: simulators agree', o['simulators_agree'], str(o['cross_check']))
    o = prof(500026, 5e8)
    h = o.get('halt') or {}
    check('500026 halts after exactly 398,807,144 steps (state A, head -4,628, span -4,637..9,091)',
          o['result']['halted'] and h.get('steps') == 398807144 and h.get('head') == -4628 and o['result']['mn'] == -4637 and o['result']['mx'] == 9091, str(o['result']) + str(h))
    check('500026: simulators agree', o['simulators_agree'], str(o['cross_check']))
    # stage 2o/2p halters: the macro engine (tools/acck.cpp) reproduces the step count.  These are NOT plain-simulator checks; the plain-C
    # confirmations (tools/jitk.py, 7e8 steps/s) were done once at registration and are recorded in machines/<id>/result.json.
    import accelk
    for mid, b, ph, steps in ((500352, 2, 0, 274885803134), (500179, 4, 2, 731608021432), (500193, -10, 0, 27489368396), (500109, -10, 0, 103010933541),
                              (500324, -12, 0, 363991983105), (500175, 12, 0, 14824162199562910), (500187, 10, 0, 5627621117811), (500451, 6, 0, 8315065337087)):
        d = accelk.decide(tm.from_list(mid), b, ph, 90, 0)
        check('%d: acck (b=%d, phase %d) halts after exactly %s steps' % (mid, b, ph, format(steps, ',')), d.get('result') == 'HALT_REPORTED' and int(d.get('steps', -1)) == steps, str(d))


def engines3_group():
    import engines3_test
    engines3_test.engines3_tests(check)


def engines3_slow_group():
    import engines3_test
    engines3_test.engines3_slow(check)


def list_tests():
    import batch
    rows = batch.main.__globals__['Pool']  # noqa: just to make sure import worked
    from multiprocessing import Pool
    L = tm.read_list()
    items = [(tm.LIST_BASE_ID + i, s, 2e6) for i, s in enumerate(L)]
    with Pool(2) as p:
        rows = p.map(batch.one, items, chunksize=4)
    bad = [r['id'] for r in rows if 'error' in r or not r['agree']]
    check('whole list at 2e6 steps: prof, Python reference and independent C agree on all %d machines' % len(rows), not bad, str(bad[:10]))
    early = [r['id'] for r in rows if str(r.get('verdict', '')).startswith('HALT')]
    check('whole list: no machine halts within 2e6 steps', not early, str(early))


def stage2_group():
    import stage2
    stage2.stage2_tests(check)


def bouncer_group():
    import bouncer_test
    bouncer_test.bouncer_tests(check)


def repwl3_group():
    import repwl3_test
    repwl3_test.repwl3_tests(check)


def rwlacc_group():
    import rwlacc_test
    rwlacc_test.rwlacc_tests(check)


def ruleset_group():
    import ruleset_test
    ruleset_test.ruleset_tests(check)


def blockdfa_group():
    import blockdfa_test
    blockdfa_test.blockdfa_tests(check)


def backward_group():
    import backward_test
    backward_test.backward_tests(check)


def bcps_h_group():
    import bcps_h_test
    bcps_h_test.bcps_h_tests(check)


def ctl_group():
    import ctl_test
    ctl_test.ctl_tests(check)


def repwlmod_group():
    import repwlmod_test
    repwlmod_test.repwlmod_tests(check)


def wfar_group():
    import wfar_test
    wfar_test.wfar_tests(check)


def stage2b_group():
    import stage2b
    stage2b.stage2b_tests(check)


def stage3_group():
    import registry_tests, deciders_contract
    registry_tests.registry_tests(check)
    deciders_contract.contract_tests(check)


if __name__ == '__main__':
    args = sys.argv[1:]
    groups = [stage0_tests, law_tests, negative_tests, stage2_group, stage2b_group, bouncer_group, ruleset_group, wfar_group, repwl3_group, blockdfa_group, repwlmod_group, ctl_group, bcps_h_group, backward_group, stage3_group, engines3_group, rwlacc_group] + ([slow_tests, engines3_slow_group] if '--slow' in args else []) + ([list_tests] if '--list' in args else [])
    for g in groups:
        try:
            g()
        except Exception:
            traceback.print_exc()
            check('%s ran without exception' % g.__name__, False)
    bad = [r for r in results if not r[1]]
    print('\n%d checks, %d failed' % (len(results), len(bad)))
    sys.exit(1 if bad else 0)
