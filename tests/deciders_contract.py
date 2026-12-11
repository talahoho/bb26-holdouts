#!/usr/bin/env python3
"""Contract tests for decider plug-ins (tools/deciders/plugins.py).  Every registered decider must come with cheap controls.

What is enforced for EACH decider in REGISTRY (a few seconds in total):
  * has a name, a non-empty version, a kind ('proof' | 'claim'), and every decide.TIERS rung names a registered decider
  * has selftests with at least one positive control (expect 'prove') and at least one negative control (expect 'not_prove');
    a halting machine must never be reported as proved/claimed non-halting
  * each selftest gives the expected outcome within its time cap
  * kind 'proof': the checker accepts the certificate of every positive control, and rejects each corruption the decider
    lists (and at least 2 corruptions must be listed); a certificate must not be accepted for a different machine
  * kind 'claim': its result is never reported as PROVED_NONHALT
  * deciders that need the network report SKIP (visible in the output), never a silent PASS
usage: python3 tests/deciders_contract.py [name ...]     (also imported by tests/run.py)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for sub in ('..', '../tools', '../tools/deciders'):
    sys.path.insert(0, os.path.join(HERE, sub))
import tm, plugins, decide
import controls


def contract_tests(check, names=None):
    skipped = []
    used = {name for rung_set in decide.TIERS.values() for name, kw in rung_set}
    check('contract: every tier rung uses a registered decider (%s)' % ', '.join(sorted(used)), used <= set(plugins.REGISTRY), str(used - set(plugins.REGISTRY)))
    for name, d in plugins.REGISTRY.items():
        if names and name not in names: continue
        tag = 'contract[%s]: ' % name
        check(tag + 'name, version and kind are set', d.name == name and bool(d.version) and d.kind in ('proof', 'claim'))
        ok, why = d.available()
        cases = d.selftests()
        check(tag + 'has a positive and a negative control', any(c.expect == 'prove' for c in cases) and any(c.expect == 'not_prove' for c in cases))
        if not ok:
            skipped.append(name); print('SKIP  %s%s - not available here: %s' % (tag, 'selftests', why)); continue
        certs = []
        for c in cases:
            r = d.run(c.string, **c.params)
            got = plugins.positive(r['result'])
            check(tag + c.name, got == (c.expect == 'prove'), 'result %s' % r['result'])
            if d.kind == 'claim':
                check(tag + 'claim decider never reports PROVED_NONHALT (%s)' % c.name, r['result'] != 'PROVED_NONHALT')
            if c.expect == 'prove' and d.kind == 'proof':
                certs.append((c, r))
        if d.kind == 'proof':
            check(tag + 'at least one certificate to test the checker with', len(certs) >= 1)
            for c, r in certs:
                cert = r['cert']
                check(tag + 'checker accepts the certificate of "%s"' % c.name, d.check(c.string, cert)[0])
                bad = d.corruptions(c.string, cert)
                check(tag + 'at least 2 corruptions are defined', len(bad) >= 2)
                for bn, bc in bad:
                    check(tag + 'checker rejects corruption "%s" (%s)' % (bn, c.name), not d.check(c.string, bc)[0])
                other = controls.CUBIC_A
                check(tag + 'certificate of "%s" is rejected for another machine' % c.name, not d.check(other, cert)[0])
    return skipped


if __name__ == '__main__':
    res = []
    def check(name, cond, detail=''):
        res.append(bool(cond)); print('%s  %s %s' % ('PASS' if cond else 'FAIL', name, ('- ' + detail) if (detail and not cond) else '')); sys.stdout.flush()
    contract_tests(check, sys.argv[1:] or None)
    print('\n%d checks, %d failed' % (len(res), res.count(False)))
    sys.exit(1 if False in res else 0)
