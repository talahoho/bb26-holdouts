"""Plug-in registry of deciders (module `plugins`).  decide.py dispatches through REGISTRY; tests/deciders_contract.py enforces the contract.

To add a decider (see tools/deciders/README.md, "Adding a decider"):
  1. write the search; if it can prove non-halting, write an INDEPENDENT checker for its certificate
  2. subclass Decider below: name, version, kind, run(), (check(), corruptions() if kind == 'proof'), selftests()
  3. add the instance to REGISTRY and put rungs using it in a tier of decide.TIERS
`python3 tests/deciders_contract.py` then runs the cheap self-tests (a few seconds per decider).  It FAILS when a registered
decider has no positive control, no negative control (a halting machine must never be proved), a proof decider without a
checker or without corruption tests, or an empty version.  A decider that cannot run here (needs the network) must say so
via `available()`; it is then reported SKIP, never PASS.

Result vocabulary of run(): PROVED_NONHALT (kind 'proof', certificate re-checked by check()), CLAIMED_NONHALT (kind 'claim':
unverified, never reported as Proved), INCONCLUSIVE, HALT_REACHABLE_IN_ABSTRACTION, LIMIT, TIMEOUT, ERROR.
"""
import copy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..'))
import tm, ngram_cps, certcheck, external

# Cheap fixed machines used as controls (strings are checked by tm.validate when a Case is built).
RIGHT_MOVER = '1RA1RA1RA1RA1RA1RA_1RA1RA1RA1RA1RA1RA'        # translated cycler: non-halting, every proof method should get it
CTL_POSITIVE = '0RB0LB3LA3RA4RB4LB_3LA2RB4LA5RB5LB2RA'      # a random machine on which Ligocki CTL1 (100, 1, 0) succeeds in 0.15 s
HALT_AT_ONCE = '------------------_------------------'        # halts at step 0
HALT_AFTER_TWO = '1RB---------------_1LA---------------'      # halts at step 2 (A reads the 1 it wrote)


class Case:
    """expect: 'prove' (decider must report a non-halting proof/claim) or 'not_prove' (it must not)."""
    def __init__(self, name, string, params, expect):
        self.name, self.string, self.params, self.expect = name, tm.validate(string), params, expect


class Decider:
    name = None; version = None
    kind = 'proof'            # 'proof': certificate + independent checker; 'claim': external, unverified
    def available(self):      # (ok, reason)
        return True, ''
    def run(self, string, **kw):
        raise NotImplementedError
    def check(self, string, cert):   # -> (ok, msg); required for kind 'proof'
        raise NotImplementedError
    def corruptions(self, string, cert):   # -> list of (name, bad_cert); the checker must reject each
        return []
    def selftests(self):      # -> list of Case
        raise NotImplementedError


class NGram(Decider):
    name = 'ngram'; version = ngram_cps.VERSION + '+' + certcheck.VERSION; kind = 'proof'
    def run(self, string, **kw):
        d = ngram_cps.decide(string, **kw)
        if d['result'] == 'PROVED_NONHALT':
            ok, msg, st = certcheck.check(string, d['cert'])
            d['check'] = {'ok': ok, 'msg': msg}
            if not ok:
                d['result'] = 'CERTIFICATE_REJECTED'
        return d
    def check(self, string, cert):
        ok, msg, _ = certcheck.check(string, cert)
        return ok, msg
    def corruptions(self, string, cert):
        out = []
        c = copy.deepcopy(cert); c['n'] += 1; out.append(('wrong n', c))
        c = copy.deepcopy(cert); c['symbols'] = c['symbols'][:1]; out.append(('truncated symbol table', c))
        c = copy.deepcopy(cert); c['SL'] = [g for g in c['SL'] if any(g)]; c['SR'] = [g for g in c['SR'] if any(g)]; out.append(('no blank n-gram', c))
        return out
    def selftests(self):
        return [Case('right-mover is proved (n=2)', RIGHT_MOVER, dict(n=2, secs=5), 'prove'),
                Case('500127 is proved only with LRU history n=3', tm.from_list(500127), dict(n=3, hist=12, lru=True, secs=10), 'prove'),
                Case('500127 plain n=3 is not proved (history is needed)', tm.from_list(500127), dict(n=3, secs=10), 'not_prove'),
                Case('machine halting at once is not proved', HALT_AT_ONCE, dict(n=2, secs=5), 'not_prove'),
                Case('machine halting after 2 steps is not proved', HALT_AFTER_TWO, dict(n=3, hist=12, lru=True, secs=5), 'not_prove')]


class LigockiCPS(Decider):
    name = 'ligocki_cps'; version = external.VERSION + '+' + external.LIGOCKI['commit'][:8]; kind = 'claim'
    def available(self):
        try:
            external.ensure_ligocki(); return True, ''
        except Exception as e:
            return False, str(e)[:120]
    def run(self, string, **kw):
        return external.run_cps(string, **kw)
    def selftests(self):
        return [Case('right-mover is claimed non-halting', RIGHT_MOVER, dict(max_block=2, secs=30), 'prove'),
                Case('machine halting after 2 steps is not claimed', HALT_AFTER_TWO, dict(max_block=2, secs=30), 'not_prove')]


class LigockiCTL(Decider):
    name = 'ligocki_ctl'; version = external.VERSION + '+' + external.LIGOCKI['commit'][:8]; kind = 'claim'
    def available(self):
        return LigockiCPS().available()
    def run(self, string, kind=1, cutoff=100, block_size=1, offset=0, secs=60, **kw):
        return external.run_ctl(string, kind, cutoff, block_size, offset, secs=secs)
    def selftests(self):
        return [Case('CTL1 claims non-halting on a fixed random machine', CTL_POSITIVE, dict(kind=1, cutoff=100, block_size=1, offset=0, secs=30), 'prove'),
                Case('machine halting after 2 steps is not claimed (CTL1)', HALT_AFTER_TWO, dict(kind=1, cutoff=100, block_size=1, offset=0, secs=30), 'not_prove')]


REGISTRY = {d.name: d for d in (NGram(), LigockiCPS(), LigockiCTL())}


def positive(result):
    return result in ('PROVED_NONHALT', 'CLAIMED_NONHALT')
