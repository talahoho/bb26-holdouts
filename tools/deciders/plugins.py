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
import controls, accelk, tm, ngram_cps, certcheck, external, checkers, repwl, block_cps, far, macro_ref, bouncer, wfar, repwl3, blockdfa, repwlmod, backward, ctl, bcps_h, ruleset, rwlacc, bdfa, bdfa2, bdfa3, bdfa4, bdfa5, bdfa6, ind

# Cheap fixed machines used as controls (strings are checked by tm.validate when a Case is built).
RIGHT_MOVER = '1RA1RA1RA1RA1RA1RA_1RA1RA1RA1RA1RA1RA'        # translated cycler: non-halting, every proof method should get it
CTL_POSITIVE = '0RB0LB3LA3RA4RB4LB_3LA2RB4LA5RB5LB2RA'      # a random machine on which Ligocki CTL1 (100, 1, 0) succeeds in 0.15 s
HALT_AT_ONCE = '------------------_------------------'        # halts at step 0
HALT_AFTER_TWO = '1RB---------------_1LA---------------'      # halts at step 2 (A reads the 1 it wrote)
REPWL_POSITIVE = '2LB3LB1LB2RA1LB4LA_1LA4RA5LA0RB1LA4LA'      # a random non-halting machine; RepWL (b=1, L=3, m=3) closes with 8 configs



class Case:
    """expect: 'prove' (decider must report a non-halting proof/claim) or 'not_prove' (it must not)."""
    def __init__(self, name, string, params, expect, generic=False):
        """generic=True: the machine may have any number of states / symbols (checked by wfar.validate, not tm.validate)."""
        self.name, self.string, self.params, self.expect = name, (wfar.validate(string) if generic else tm.validate(string)), params, expect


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
                Case('the LRU control is proved only with LRU history n=3', controls.LRU_HISTORY, dict(n=3, hist=12, lru=True, secs=10), 'prove'),
                Case('the LRU control with plain n=3 is not proved (history is needed)', controls.LRU_HISTORY, dict(n=3, secs=10), 'not_prove'),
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


class LigockiMacro(Decider):
    """Ligocki's Macro_Simulator pipeline (reverse-engineer, block search, CTL2, accelerated simulator with the recursive rule prover).
    Claim only: INF_PROOF_SYSTEM / INF_MACRO_STEP / INF_CHAIN_STEP come without a certificate."""
    name = 'ligocki_macro'; version = external.VERSION + '+macro-' + external.LIGOCKI_MACRO['commit'][:8]; kind = 'claim'
    def available(self):
        try:
            external.ensure_macro(); return True, ''
        except Exception as e:
            return False, str(e)[:120]
    def run(self, string, config='rec', secs=15, **kw):
        return external.run_macro(string, config, secs)
    def selftests(self):
        return [Case('right-mover is claimed non-halting', RIGHT_MOVER, dict(config='rec', secs=20), 'prove'),
                Case('machine halting after 2 steps is not claimed', HALT_AFTER_TWO, dict(config='rec', secs=20), 'not_prove')]


class AccelK(Decider):
    """Block-macro engine for any alphabet (tools/acck.cpp): phase-aligned blocks, exact in-engine non-halt reasoning, longitudinal extrapolation.
    Claim only: its non-halting verdicts (inner block loop, run-away, exact edge repeat) have no independent checker."""
    name = 'accel_k'; version = accelk.VERSION; kind = 'claim'
    def available(self):
        try:
            accelk.ensure(); return True, ''
        except Exception as e:
            return False, str(e)[:120]
    def run(self, string, b=6, phase=0, secs=10, fit=1, **kw):
        # b > 0: direct block of b cells; b < 0: hashlife node of 2^(-b) cells
        return accelk.decide(string, b, phase, secs, fit)
    def selftests(self):
        return [Case('right-mover is claimed non-halting (run-away over blank tape)', RIGHT_MOVER, dict(b=2, secs=5), 'prove'),
                Case('machine halting at once is not claimed', HALT_AT_ONCE, dict(b=2, secs=5), 'not_prove'),
                Case('machine halting after 2 steps is not claimed (b=3, phase 1)', HALT_AFTER_TWO, dict(b=3, phase=1, secs=5), 'not_prove'),
                Case('a halter (halts after 3,398,524,063 steps) is not claimed', controls.HALTS_3E9, dict(b=6, secs=20), 'not_prove'),
                Case('right-mover is claimed non-halting with hashlife blocks (b = -3: 8-cell nodes)', RIGHT_MOVER, dict(b=-3, secs=5), 'prove'),
                Case('machine halting after 2 steps is not claimed (hashlife blocks, phase 3)', HALT_AFTER_TWO, dict(b=-4, phase=3, secs=5), 'not_prove'),
                Case('a halter (halts after 398,807,144 steps) is not claimed (hashlife blocks)', controls.HALTS_4E8, dict(b=-10, secs=30), 'not_prove')]


def _prove_and_check(mod, string, kw):
    """Run a search module; a certificate is always re-checked by the independent checker before it is reported."""
    d = mod.decide(string, **kw)
    if d['result'] == 'PROVED_NONHALT':
        ok, msg, st, ver = checkers.check(string, d['cert'])
        d['check'] = {'ok': ok, 'msg': msg, 'checker': ver}
        if not ok:
            d['result'] = 'CERTIFICATE_REJECTED'
    return d


class _CertDecider(Decider):
    """Shared plumbing for the new proof deciders: run, check through checkers.check, standard corruption helpers."""
    kind = 'proof'
    def check(self, string, cert):
        ok, msg, _, _ = checkers.check(string, cert)
        return ok, msg


class RepWL(_CertDecider):
    name = 'repwl'; version = repwl.VERSION + '+' + checkers.CHECKERS['repwl'].VERSION
    def run(self, string, **kw):
        return _prove_and_check(repwl, string, kw)
    def corruptions(self, string, cert):
        out = []
        c = copy.deepcopy(cert); c['configs'] = [x for x in c['configs'] if not (x[0] == 0 and x[1] == 0 and x[2] == [] and x[3] == [])]; out.append(('start config removed', c))
        c = copy.deepcopy(cert); c['configs'] = c['configs'][:1] if len(c['configs']) > 1 else c['configs'] + [[1, 0, [], []]]; out.append(('configs truncated / bogus config added', c))
        c = copy.deepcopy(cert); c['m'] += 1; out.append(('m changed (normal forms no longer match)', c))
        c = copy.deepcopy(cert); c['blocks'] = c['blocks'][:1]; out.append(('block table truncated', c))
        return out
    def selftests(self):
        return [Case('right-mover is proved (b=1)', RIGHT_MOVER, dict(b=1, Lmax=2, m=2, secs=5), 'prove'),
                Case('a random machine with an 8-config closed word list is proved (b=1)', REPWL_POSITIVE, dict(b=1, Lmax=3, m=3, secs=5), 'prove'),
                Case('right-mover is proved (b=2)', RIGHT_MOVER, dict(b=2, Lmax=3, m=3, secs=5), 'prove'),
                Case('machine halting at once is not proved', HALT_AT_ONCE, dict(b=1, Lmax=2, m=2, secs=5), 'not_prove'),
                Case('machine halting after 2 steps is not proved (b=2)', HALT_AFTER_TWO, dict(b=2, Lmax=2, m=2, secs=5), 'not_prove'),
                Case('a halter (halts after 3,398,524,063 steps) is not proved', controls.HALTS_3E9, dict(b=2, Lmax=3, m=3, secs=5, max_configs=5000), 'not_prove')]


class BlockCPS(_CertDecider):
    name = 'block_cps'; version = block_cps.VERSION + '+' + checkers.CHECKERS['block_cps'].VERSION
    def run(self, string, **kw):
        return _prove_and_check(block_cps, string, kw)
    def corruptions(self, string, cert):
        out = []
        c = copy.deepcopy(cert); c['n'] += 1; out.append(('wrong n', c))
        c = copy.deepcopy(cert); c['blocks'] = c['blocks'][:1]; out.append(('truncated block table', c))
        c = copy.deepcopy(cert); c['SL'] = [g for g in c['SL'] if any(g)]; c['SR'] = [g for g in c['SR'] if any(g)]; out.append(('no blank n-gram', c))
        c = copy.deepcopy(cert); c['b'] = c['b'] + 1; out.append(('wrong block size', c))
        return out
    def selftests(self):
        return [Case('right-mover is proved (b=1, n=2)', RIGHT_MOVER, dict(b=1, n=2, secs=5), 'prove'),
                Case('the block control is proved (b=4, n=3)', controls.BLOCK_CPS, dict(b=4, n=3, secs=20), 'prove'),
                Case('the block control is not proved by plain n=2 blocks of 1 (blocks are needed)', controls.BLOCK_CPS, dict(b=1, n=2, secs=5), 'not_prove'),
                Case('right-mover is proved (b=3, n=2)', RIGHT_MOVER, dict(b=3, n=2, secs=5), 'prove'),
                Case('machine halting at once is not proved', HALT_AT_ONCE, dict(b=2, n=2, secs=5), 'not_prove'),
                Case('machine halting after 2 steps is not proved', HALT_AFTER_TWO, dict(b=2, n=3, secs=5), 'not_prove'),
                Case('a halter (halts after 3,398,524,063 steps) is not proved', controls.HALTS_3E9, dict(b=2, n=3, secs=5, max_ctx=50000), 'not_prove')]


class FAR(_CertDecider):
    name = 'far'; version = far.VERSION + '+' + checkers.CHECKERS['far'].VERSION
    def available(self):
        return far.available()
    def run(self, string, **kw):
        return _prove_and_check(far, string, kw)
    def corruptions(self, string, cert):
        out = []
        c = copy.deepcopy(cert); c['alpha'] = [0] * len(c['alpha']); out.append(('alpha zeroed (start weight 0)', c))
        c = copy.deepcopy(cert); c['beta'] = [0] * len(c['beta']); out.append(('beta zeroed (start weight 0)', c))
        c = copy.deepcopy(cert); c['B'][0][0] = [[0] * len(r) for r in c['B'][0][0]]; out.append(('start-cell matrix zeroed', c))
        c = copy.deepcopy(cert); d = c['d']; c['L'][0] = c['L'][0][:-1] if d > 1 else [[0]]; out.append(('malformed matrix shape' if d > 1 else 'blank matrix zeroed', c))
        T = tm.parse(string); w, dr, q2 = T[(0, 0)]
        c = copy.deepcopy(cert); key = 'L' if dr == 1 else 'R'; c[key][w] = [[0] * len(r) for r in c[key][w]]; out.append(('matrix of the symbol written at the start zeroed', c))
        return out
    def selftests(self):
        return [Case('right-mover is proved (d=1 shared)', RIGHT_MOVER, dict(d=1, shared=True, conflicts=20000), 'prove'),
                Case('the d=2 control is proved (d=2 separate automata)', controls.FAR_D2, dict(d=2, shared=False, conflicts=20000), 'prove'),
                Case('the d=3 control is proved (d=3 separate automata)', controls.FAR_D3, dict(d=3, shared=False, conflicts=20000), 'prove'),
                Case('the d=3 control is not proved by deterministic automata with 3 states', controls.FAR_D3, dict(d=3, shared=False, det=True, conflicts=20000), 'not_prove'),
                Case('right-mover is proved (d=2 separate automata)', RIGHT_MOVER, dict(d=2, shared=False, conflicts=20000), 'prove'),
                Case('right-mover is proved (d=2 deterministic)', RIGHT_MOVER, dict(d=2, shared=False, det=True, conflicts=20000), 'prove'),
                Case('machine halting at once is not proved', HALT_AT_ONCE, dict(d=2, conflicts=20000), 'not_prove'),
                Case('machine halting after 2 steps is not proved', HALT_AFTER_TWO, dict(d=3, conflicts=20000), 'not_prove'),
                Case('a halter (halts after 3,398,524,063 steps) is not proved', controls.HALTS_3E9, dict(d=3, conflicts=20000), 'not_prove')]


BOUNCER_A = '3LB1LB4LB2RB0RA0RA_5RA1RA0LB4RB2LB3LA'    # random non-halting bouncer, one growing block of 4 cells plus literals; proved at budget 200000
BOUNCER_B = '2LB---2RB3RB4LA1RA_1RA2RB2LB5LA5RB1LB'    # random non-halting bouncer, one growing block of 1 cell


class Bouncer(_CertDecider):
    name = 'bouncer'; version = bouncer.VERSION + '+' + checkers.CHECKERS['bouncer'].VERSION
    def run(self, string, **kw):
        return _prove_and_check(bouncer, string, kw)
    def corruptions(self, string, cert):
        out = []
        c = copy.deepcopy(cert); c['T0'] += 1; out.append(('base step T0 shifted', c))
        c = copy.deepcopy(cert); c['n0'] += 1; out.append(('n0 shifted (S(n0) no longer the tape at T0)', c))
        c = copy.deepcopy(cert); c['mirror'] = not c['mirror']; out.append(('mirror flipped', c))
        c = copy.deepcopy(cert); c['q'] = 1 - c['q']; out.append(('state flipped', c))
        c = copy.deepcopy(cert)
        for half in ('L', 'R'):
            for x in c[half]:
                if isinstance(x, dict): x['a'] = -1; break
            else: continue
            break
        out.append(('negative growth rate', c))
        c = copy.deepcopy(cert)
        for half in ('L', 'R'):
            for x in c[half]:
                if isinstance(x, dict): x['b'] += 1; break
            else: continue
            break
        out.append(('block exponent offset changed', c))
        c = copy.deepcopy(cert); c['R'] = c['R'] + [1]; out.append(('extra literal cell appended', c))
        return out
    def selftests(self):
        return [Case('random bouncer A is proved (budget 200000)', BOUNCER_A, dict(budget=200_000, secs=20), 'prove'),
                Case('random bouncer B is proved (budget 200000)', BOUNCER_B, dict(budget=200_000, secs=20), 'prove'),
                Case('right-mover is proved', RIGHT_MOVER, dict(budget=20_000, secs=10), 'prove'),
                Case('machine halting at once is not proved', HALT_AT_ONCE, dict(budget=20_000, secs=5), 'not_prove'),
                Case('machine halting after 2 steps is not proved', HALT_AFTER_TWO, dict(budget=20_000, secs=5), 'not_prove'),
                Case('a halter (halts after 3,398,524,063 steps) is not proved', controls.HALTS_3E9, dict(budget=200_000, secs=10), 'not_prove')]


class RuleSet(_CertDecider):
    name = 'ruleset'; version = ruleset.VERSION + '+' + checkers.CHECKERS['ruleset'].VERSION
    def run(self, string, **kw):
        return _prove_and_check(ruleset, string, kw)
    def corruptions(self, string, cert):
        out = []
        c = copy.deepcopy(cert); c['T0'] += 1; out.append(('base step T0 shifted', c))
        c = copy.deepcopy(cert); c['mirror'] = not c['mirror']; out.append(('mirror flipped', c))
        c = copy.deepcopy(cert); c['top']['shift'] = {k: v + '+1' for k, v in c['top']['shift'].items()}; out.append(('top shift changed', c))
        c = copy.deepcopy(cert); c['top']['rhs']['R'] = c['top']['rhs']['R'] + [1]; out.append(('extra cell in top.rhs', c))
        if c['rules']:
            c = copy.deepcopy(cert); c['rules'] = c['rules'][1:]; out.append(('first lemma deleted', c))
            c = copy.deepcopy(cert); c['rules'] = c['rules'][::-1]; out.append(('lemma order reversed', c))
            c = copy.deepcopy(cert); c['top']['proof'] = c['top']['proof'][1:]; out.append(('first lemma application of the top proof removed', c))
            ind = [r for r in c['rules'] if r.get('ind')]
            if ind:
                r = ind[0]; r['step'][-1]['sigma'][r['ind']] = r['ind']; out.append(('self application does not decrease the measure', c))
                c = copy.deepcopy(cert); r = [r for r in c['rules'] if r.get('ind')][0]; r['ind'] = None; r['proof'] = r['step']; out.append(('induction removed from a self-calling lemma', c))
        return out
    def selftests(self):
        return [Case('a machine with two nested loops per sweep is proved', controls.NESTED_LOOPS, dict(budget=300_000, secs=40), 'prove'),
                Case('random bouncer A is proved (budget 200000)', BOUNCER_A, dict(budget=200_000, secs=20), 'prove'),
                Case('right-mover is proved', RIGHT_MOVER, dict(budget=20_000, secs=10), 'prove'),
                Case('machine halting at once is not proved', HALT_AT_ONCE, dict(budget=20_000, secs=5), 'not_prove'),
                Case('machine halting after 2 steps is not proved', HALT_AFTER_TWO, dict(budget=20_000, secs=5), 'not_prove'),
                Case('a halter (halts after 3,398,524,063 steps) is not proved', controls.HALTS_3E9, dict(budget=200_000, secs=10), 'not_prove')]


REPWL3_NEEDS_B2 = '5LB5RA5RB1RA1RA3LA_3RA1LA5RB0LB2RB3RB'    # random machine: closes at b=2, T=2 (215 configs); with b=1, T=2 or 3 the halves grow without bound
REPWL3_NEEDS_T3 = '2RB0LB5RB4RA2RA3LA_0LA4RB0RA2RA3RB4RA'    # random machine: closes at b=1, T=3 (81 configs); T=2 does not close
REPWL3_BB5 = '0RB---_1LA0LC_1RD1LC_1LC0RE_1LB1RE'    # BB(5) machine decided by mxdys' RepWL with block size 2, threshold 3 (bbchallenge-deciders, Coq-BB5 parameter list)


class RepWL3(_CertDecider):
    name = 'repwl3'; version = repwl3.VERSION + '+' + checkers.CHECKERS['repwl3'].VERSION
    def run(self, string, **kw):
        return _prove_and_check(repwl3, string, kw)
    def corruptions(self, string, cert):
        out = []
        c = copy.deepcopy(cert); c['configs'] = [x for x in c['configs'] if not (x[0] == 0 and x[1] == 0 and x[2] == [] and x[3] == [])]; out.append(('start config removed', c))
        if len(cert['configs']) > 1:
            c = copy.deepcopy(cert); c['configs'] = [x for x in c['configs'] if not (x[0] == 0 and x[1] == 0 and x[2] == [] and x[3] == [])][1:] + [[0, 0, [], []]]; out.append(('a reachable config removed', c))
        c = copy.deepcopy(cert); c['configs'].append([0, 0, [[0, 1, 0]], []]); out.append(('config not in normal form (trailing blank item) added', c))
        c = copy.deepcopy(cert); c['configs'][0][1] = len(c['blocks']) + 5; out.append(('head block id out of range', c))
        c = copy.deepcopy(cert); c['blocks'][0][0] = 1; out.append(('blank block corrupted', c))
        c = copy.deepcopy(cert); c['b'] += 1; out.append(('block size changed', c))
        c = copy.deepcopy(cert); c['blocks'] = c['blocks'][:1]; out.append(('block table truncated', c))
        return out
    def selftests(self):
        return [Case('right-mover is proved (b=1, T=2)', RIGHT_MOVER, dict(b=1, T=2, secs=5), 'prove'),
                Case('right-mover is proved (b=3, T=3)', RIGHT_MOVER, dict(b=3, T=3, secs=5), 'prove'),
                Case('a machine that needs block size 2 is proved (b=2, T=2)', REPWL3_NEEDS_B2, dict(b=2, T=2, secs=10), 'prove'),
                Case('the same machine is not proved with b=1, T=2', REPWL3_NEEDS_B2, dict(b=1, T=2, secs=10, max_configs=20000), 'not_prove'),
                Case('a machine that needs exponent threshold 3 is proved (b=1, T=3)', REPWL3_NEEDS_T3, dict(b=1, T=3, secs=10), 'prove'),
                Case('the same machine is not proved with T=2', REPWL3_NEEDS_T3, dict(b=1, T=2, secs=10, max_configs=20000), 'not_prove'),
                Case('a BB(5) machine from the published RepWL parameter list is proved (b=2, T=3)', REPWL3_BB5, dict(b=2, T=3, secs=10), 'prove', generic=True),
                Case('the same machine is not proved with a too small block size (b=1)', REPWL3_BB5, dict(b=1, T=2, secs=10, max_configs=5000), 'not_prove', generic=True),
                Case('machine halting at once is not proved', HALT_AT_ONCE, dict(b=1, T=2, secs=5), 'not_prove'),
                Case('machine halting after 2 steps is not proved (b=2)', HALT_AFTER_TWO, dict(b=2, T=3, secs=5), 'not_prove'),
                Case('a halter (halts after 3,398,524,063 steps) is not proved', controls.HALTS_3E9, dict(b=2, T=3, secs=5, max_configs=5000), 'not_prove')]


WFAR_IRREGULAR = '1RB---_0RC1LC_1RD1RC_1LE1LD_0RA0LE'   # a 5-state 2-symbol machine decided by MITM-WFAR only with non-zero weights (community list, Iijil1 SolvedFullCerts.txt)


WFAR_6SYM = '2RB0LB0RA1LB2LB3LB_5LA---2RA5RB5RB2LB'   # random 2-state 6-symbol machine: proved at n=9 with one weight pair; no MITM-DFA proof (no weights) up to n=10; Boolean FAR d=2,3 fails


class WFAR(_CertDecider):
    name = 'wfar'; version = wfar.VERSION + '+' + checkers.CHECKERS['wfar'].VERSION
    def run(self, string, **kw):
        return _prove_and_check(wfar, string, kw)
    def corruptions(self, string, cert):
        out = []
        acc = cert['accept']
        c = copy.deepcopy(cert); c['accept'] = [e for e in c['accept'] if e[:4] != [0, 0, 0, 0]]; out.append(('start tuple removed', c))
        c = copy.deepcopy(cert)
        for e in c['accept']:
            if e[:4] == [0, 0, 0, 0]: e[4], e[5] = 1, 2
        out.append(('start interval excludes weight 0', c))
        if len(acc) > 1:
            c = copy.deepcopy(cert); c['accept'] = [e for e in c['accept'] if e[:4] != [0, 0, 0, 0]][-1:] + [e for e in c['accept'] if e[:4] == [0, 0, 0, 0]]; out.append(('all but the start tuple and one other removed', c))
        c = copy.deepcopy(cert); c['L']['delta'][0][0] = [1, 0]; out.append(('left leading-blank invariant broken', c))
        c = copy.deepcopy(cert); c['R']['delta'][0][0] = [0, 1]; out.append(('right leading-blank weight 1', c))
        c = copy.deepcopy(cert); c['L']['delta'][1] = c['L']['delta'][1][:-1]; out.append(('left WA transition row truncated', c))
        nq, k, Tm = wfar.parse_machine(string)
        halting = [(q, a) for (q, a), r in sorted(Tm.items()) if r is None]
        if halting:
            q, a = halting[0]; c = copy.deepcopy(cert); c['accept'].append([q, a, 0, 0, None, None]); out.append(('halting cell accepted', c))
        c = copy.deepcopy(cert); c['accept'] = []; out.append(('empty accept set', c))
        return out
    def selftests(self):
        return [Case('right-mover is proved', RIGHT_MOVER, dict(n=8, nodes=2_000_000, secs=20), 'prove'),
                Case('community irregular machine (needs weights) is proved with n=9, one weight pair, memory 1', WFAR_IRREGULAR, dict(n=9, wpairs=1, mem=1, nodes=2_000_000, secs=20), 'prove', generic=True),
                Case('the same machine is not proved without weights (regular MITM-DFA, n=9, memory 1)', WFAR_IRREGULAR, dict(n=9, wpairs=0, mem=1, nodes=2_000_000, secs=20), 'not_prove', generic=True),
                Case('a 2-state 6-symbol machine needing weights is proved (n=10, one weight pair)', WFAR_6SYM, dict(n=10, wpairs=1, nodes=3_000_000, secs=30), 'prove'),
                Case('the same machine is not proved without weights (n=10)', WFAR_6SYM, dict(n=10, wpairs=0, nodes=3_000_000, secs=30), 'not_prove'),
                Case('machine halting at once is not proved', HALT_AT_ONCE, dict(n=8, wpairs=1, nodes=2_000_000, secs=20), 'not_prove'),
                Case('machine halting after 2 steps is not proved', HALT_AFTER_TWO, dict(n=8, wpairs=1, nodes=2_000_000, secs=20), 'not_prove'),
                Case('a halter (halts after 3,398,524,063 steps) is not proved', controls.HALTS_3E9, dict(n=10, wpairs=1, nodes=2_000_000, secs=60), 'not_prove')]


BLOCKDFA_BB6 = '1RB0LE_0RC0RB_0LD1LE_1LD0LA_1LA0LF_---0LE'    # BB(6) machine from mxdys' RWL_mod list (busycoq BB6 branch): b=2, mnc 1, mod 5, len1 4, len2 0


class BlockDFA(_CertDecider):
    name = 'blockdfa'; version = blockdfa.VERSION + '+' + checkers.CHECKERS['blockdfa'].VERSION
    def run(self, string, **kw):
        return _prove_and_check(blockdfa, string, kw)
    def corruptions(self, string, cert):
        out = []
        c = copy.deepcopy(cert); c['tuples'] = [t for t in c['tuples'] if t != [0, 0, 0, 0]]; out.append(('start tuple removed', c))
        if len(cert['tuples']) > 2:
            c = copy.deepcopy(cert); c['tuples'] = [t for t in c['tuples'] if t != [0, 0, 0, 0]][1:] + [[0, 0, 0, 0]]; out.append(('a reachable tuple removed', c))
        c = copy.deepcopy(cert); c['edgesL'] = [e for e in c['edgesL'] if e[:2] != [0, 0]]; out.append(('left blank loop removed', c))
        c = copy.deepcopy(cert); c['edgesR'] = [e for e in c['edgesR'] if e[:2] != [0, 0]]; out.append(('right blank loop removed', c))
        if len(cert['edgesL']) > 1:
            c = copy.deepcopy(cert); c['edgesL'] = c['edgesL'][:1] + c['edgesL'][2:]; out.append(('a left edge removed', c))
            c = copy.deepcopy(cert); e = c['edgesL'][1]; c['edgesL'].append([e[0], e[1], (e[2] + 1) % c['states']]); out.append(('left edge listed with two targets', c))
        c = copy.deepcopy(cert); c['edgesR'] = []; out.append(('right edge table emptied', c))
        c = copy.deepcopy(cert); c['blocks'][0][0] = 1; out.append(('blank block corrupted', c))
        c = copy.deepcopy(cert); c['blocks'] = c['blocks'][:1]; out.append(('block table truncated', c))
        c = copy.deepcopy(cert); c['b'] += 1; out.append(('block size changed', c))
        c = copy.deepcopy(cert); c['tuples'][0][2] = c['states'] + 3; out.append(('state id out of range', c))
        nq, k, Tm = repwl3.parse_machine(string)
        halting = [(q, a) for (q, a), r in sorted(Tm.items()) if r is None]
        if halting and cert['b'] == 1:
            q, a = halting[0]; c = copy.deepcopy(cert); c['tuples'].append([2 * q, a, 0, 0]); out.append(('halting cell listed', c))
        c = copy.deepcopy(cert); c['tuples'] = []; out.append(('empty tuple set', c))
        return out
    def selftests(self):
        return [Case('right-mover is proved (b=1, mnc 2, mod 1, len1 2)', RIGHT_MOVER, dict(b=1, mnc=2, mod=1, len1=2, len2=0, secs=5), 'prove'),
                Case('a BB(6) machine from mxdys\' RWL_mod list is proved (b=2, mnc 1, mod 5, len1 4)', BLOCKDFA_BB6, dict(b=2, mnc=1, mod=5, len1=4, len2=0, max_states=100000, max_tuples=300000, secs=30), 'prove', generic=True),
                Case('the same machine is not proved with modulus 1 (no parity/period information)', BLOCKDFA_BB6, dict(b=2, mnc=1, mod=1, len1=4, len2=0, max_states=100000, max_tuples=300000, secs=30), 'not_prove', generic=True),
                Case('the same machine is not proved with history length 2', BLOCKDFA_BB6, dict(b=2, mnc=1, mod=5, len1=2, len2=0, max_states=100000, max_tuples=300000, secs=30), 'not_prove', generic=True),
                Case('the same machine is not proved with block size 1', BLOCKDFA_BB6, dict(b=1, mnc=1, mod=5, len1=4, len2=0, max_states=100000, max_tuples=300000, secs=30), 'not_prove', generic=True),
                Case('machine halting at once is not proved', HALT_AT_ONCE, dict(b=1, mnc=2, mod=2, len1=2, len2=1, secs=5), 'not_prove'),
                Case('machine halting after 2 steps is not proved (b=2)', HALT_AFTER_TWO, dict(b=2, mnc=2, mod=2, len1=2, len2=1, secs=5), 'not_prove'),
                Case('a halter (halts after 3,398,524,063 steps) is not proved', controls.HALTS_3E9, dict(b=2, mnc=2, mod=2, len1=2, len2=1, max_states=5000, max_tuples=20000, secs=10), 'not_prove')]


REPWLMOD_A = '2LB1RA1RC_2RA0RC1LC_0LB2LC1LA'                 # 3-state 3-symbol machine found by a random hunt: proved with modulus 2 (b=1, T=2), not with modulus 1 (plain RepWL)
REPWLMOD_B = '1LC0RE_1RA0RC_1RB1RE_1LD0LB_0RD0LA'           # 5-state 2-symbol machine, same property


class RepWLMod(_CertDecider):
    name = 'repwlmod'; version = repwlmod.VERSION + '+' + checkers.CHECKERS['repwlmod'].VERSION
    def run(self, string, **kw):
        return _prove_and_check(repwlmod, string, kw)
    def corruptions(self, string, cert):
        out = []
        c = copy.deepcopy(cert); c['configs'] = [x for x in c['configs'] if not (x[0] == 0 and x[1] == 0 and x[2] == [] and x[3] == [])]; out.append(('start config removed', c))
        if len(cert['configs']) > 1:
            c = copy.deepcopy(cert); c['configs'] = [x for x in c['configs'] if not (x[0] == 0 and x[1] == 0 and x[2] == [] and x[3] == [])][1:] + [[0, 0, [], []]]; out.append(('a reachable config removed', c))
        c = copy.deepcopy(cert); c['configs'].append([0, 0, [[0, 1, 0]], []]); out.append(('config not in normal form (trailing blank item) added', c))
        c = copy.deepcopy(cert); c['configs'].append([0, 0, [[1, cert['T'], 0]], []]); out.append(('exact item with count T added', c))
        c = copy.deepcopy(cert); c['configs'].append([0, 0, [[1, cert['m'], 1]], []]); out.append(('modular item with residue m added', c))
        c = copy.deepcopy(cert); c['configs'][0][1] = len(c['blocks']) + 5; out.append(('head block id out of range', c))
        c = copy.deepcopy(cert); c['blocks'][0][0] = 1; out.append(('blank block corrupted', c))
        c = copy.deepcopy(cert); c['m'] += 1; out.append(('modulus changed', c))
        c = copy.deepcopy(cert); c['T'] += 1; out.append(('threshold changed', c))
        c = copy.deepcopy(cert); c['blocks'] = c['blocks'][:1]; out.append(('block table truncated', c))
        return out
    def selftests(self):
        return [Case('right-mover is proved (b=1, T=2, m=2)', RIGHT_MOVER, dict(b=1, T=2, m=2, secs=5), 'prove'),
                Case('a machine that needs the modulus is proved (b=1, T=2, m=2)', REPWLMOD_A, dict(b=1, T=2, m=2, secs=10), 'prove', generic=True),
                Case('the same machine is not proved with modulus 1 (plain RepWL)', REPWLMOD_A, dict(b=1, T=2, m=1, secs=10, max_configs=20000), 'not_prove', generic=True),
                Case('a second machine that needs the modulus is proved (b=1, T=2, m=2)', REPWLMOD_B, dict(b=1, T=2, m=2, secs=10, max_configs=20000), 'prove', generic=True),
                Case('the same machine is not proved with modulus 1', REPWLMOD_B, dict(b=1, T=2, m=1, secs=10, max_configs=20000), 'not_prove', generic=True),
                Case('machine halting at once is not proved', HALT_AT_ONCE, dict(b=1, T=2, m=2, secs=5), 'not_prove'),
                Case('machine halting after 2 steps is not proved (b=2)', HALT_AFTER_TWO, dict(b=2, T=3, m=2, secs=5), 'not_prove'),
                Case('a halter (halts after 3,398,524,063 steps) is not proved', controls.HALTS_3E9, dict(b=2, T=3, m=2, secs=5, max_configs=5000), 'not_prove')]


BACKWARD_K2 = '3RB1RA4LB4RA---4LB_2RB5RB1RB2LA0RB1RB'   # a random machine: the backward closure excludes the start at radius 2 (36 patterns), not at radius 1
BACKWARD_K2B = '0RA0RA3LA0LB4LA1LA_5LA---5RA4LB5LA4LA'  # same property, 92 patterns


class Backward(_CertDecider):
    name = 'backward'; version = backward.VERSION + '+' + checkers.CHECKERS['backward'].VERSION
    def run(self, string, **kw):
        return _prove_and_check(backward, string, kw)
    def corruptions(self, string, cert):
        out = []
        nq, ns, Tm = repwl3.parse_machine(string)
        halting = [(q, a) for (q, a), r in sorted(Tm.items()) if r is None]
        c = copy.deepcopy(cert); c['patterns'].append([0, [], 0, []]); out.append(('pattern matching the start configuration added', c))
        if halting:
            q, a = halting[0]
            c = copy.deepcopy(cert); c['patterns'] = [p for p in c['patterns'] if not (p[0] == q and p[2] == a and not p[1] and not p[3])]; out.append(('a halting pattern removed', c))
        rest = [p for p in cert['patterns'] if p[1] or p[3]]
        if rest:
            c = copy.deepcopy(cert); c['patterns'].remove(rest[len(rest) // 2]); out.append(('a derived pattern removed', c))
        c = copy.deepcopy(cert); c['patterns'] = []; out.append(('empty pattern set', c))
        c = copy.deepcopy(cert); c['patterns'][0][0] = 7; out.append(('state id out of range', c))
        c = copy.deepcopy(cert); c['k'] = 0; out.append(('radius 0', c))
        return out
    def selftests(self):
        return [Case('a random machine is proved at radius 2 (36 patterns)', BACKWARD_K2, dict(k=2, secs=5), 'prove'),
                Case('the same machine is not proved at radius 1 (too coarse)', BACKWARD_K2, dict(k=1, secs=5), 'not_prove'),
                Case('a second random machine is proved at radius 2 (92 patterns)', BACKWARD_K2B, dict(k=2, secs=5), 'prove'),
                Case('machine halting at once is not proved', HALT_AT_ONCE, dict(k=2, secs=5), 'not_prove'),
                Case('machine halting after 2 steps is not proved', HALT_AFTER_TWO, dict(k=3, secs=5), 'not_prove'),
                Case('a halter (halts after 3,398,524,063 steps) is not proved', controls.HALTS_3E9, dict(k=3, secs=10, max_patterns=200_000), 'not_prove')]


class CTL(_CertDecider):
    name = 'ctl'; version = ctl.VERSION + '+' + checkers.CHECKERS['ctl'].VERSION
    def run(self, string, **kw):
        return _prove_and_check(ctl, string, kw)
    def corruptions(self, string, cert):
        out = []
        c = copy.deepcopy(cert); c['cutoff'] = 0; out.append(('cutoff 0 (head not on a block edge)', c))
        c = copy.deepcopy(cert); c['table'] = {k: [[x for x in v[0] if not any(x)], v[1], v[2]] for k, v in c['table'].items()}; out.append(('left sets stripped of every non-blank block', c))
        c = copy.deepcopy(cert); k0 = sorted(c['table'])[0]; c['table'][k0][0] = [x for x in c['table'][k0][0] if any(x)]; out.append(('blank block removed from a set', c))
        c = copy.deepcopy(cert); c['table'] = {}; out.append(('empty table', c))
        c = copy.deepcopy(cert); c['b'] = c['b'] + 1; out.append(('block size changed', c))
        c = copy.deepcopy(cert); k0 = sorted(c['table'])[-1]; c['table'][k0] = [[], [], []]; out.append(('a row emptied', c))
        return out
    def selftests(self):
        return [Case('right-mover is proved (b=1)', RIGHT_MOVER, dict(b=1, offset=0, cutoff=10), 'prove'),
                Case('a random machine (Ligocki CTL1 positive) is proved, b=1', CTL_POSITIVE, dict(b=1, offset=0, cutoff=100), 'prove'),
                Case('the same machine is proved with b=2', CTL_POSITIVE, dict(b=2, offset=0, cutoff=100), 'prove'),
                Case('machine halting at once is not proved', HALT_AT_ONCE, dict(b=1, offset=0, cutoff=1), 'not_prove'),
                Case('machine halting after 2 steps is not proved', HALT_AFTER_TWO, dict(b=1, offset=0, cutoff=1), 'not_prove'),
                Case('a halter (halts after 3,398,524,063 steps) is not proved', controls.HALTS_3E9, dict(b=2, offset=0, cutoff=50, max_blocks=5000), 'not_prove')]


class BlockCPSHist(_CertDecider):
    name = 'bcps_h'; version = bcps_h.VERSION + '+' + checkers.CHECKERS['bcps_h'].VERSION
    def run(self, string, **kw):
        return _prove_and_check(bcps_h, string, kw)
    def corruptions(self, string, cert):
        out = []
        c = copy.deepcopy(cert); c['n'] += 1; out.append(('wrong n', c))
        c = copy.deepcopy(cert); c['symbols'] = c['symbols'][:1]; out.append(('truncated symbol table', c))
        c = copy.deepcopy(cert); c['SL'] = [g for g in c['SL'] if any(g)]; c['SR'] = [g for g in c['SR'] if any(g)]; out.append(('no blank n-gram', c))
        c = copy.deepcopy(cert); c['blocks'] = c['blocks'][:1]; out.append(('block table truncated', c))
        c = copy.deepcopy(cert); c['SR'] = c['SR'][:len(c['SR']) // 2] if len(c['SR']) > 2 else []; out.append(('right n-gram set halved', c))
        if cert['hist'] >= 2 and any(len(hs) >= 2 for _, hs in cert['symbols']):
            c = copy.deepcopy(cert); c['lru'] = not c['lru']; out.append(('history policy flipped', c))
        return out
    def selftests(self):
        return [Case('right-mover is proved (b=2, n=2, history 1)', RIGHT_MOVER, dict(b=2, n=2, hist=1, secs=5), 'prove'),
                Case('the LRU control is proved with b=1, n=3, LRU history', controls.LRU_HISTORY, dict(b=1, n=3, hist=12, lru=True, secs=10), 'prove'),
                Case('the block control is proved with b=4, n=3, history 1', controls.BLOCK_CPS, dict(b=4, n=3, hist=1, secs=20), 'prove'),
                Case('the LRU control with b=1, n=3 and no history is not proved', controls.LRU_HISTORY, dict(b=1, n=3, secs=10), 'not_prove'),
                Case('machine halting at once is not proved', HALT_AT_ONCE, dict(b=2, n=2, hist=2, secs=5), 'not_prove'),
                Case('machine halting after 2 steps is not proved', HALT_AFTER_TWO, dict(b=2, n=3, hist=12, lru=True, secs=5), 'not_prove'),
                Case('a halter (halts after 3,398,524,063 steps) is not proved', controls.HALTS_3E9, dict(b=2, n=3, hist=1, secs=5, max_ctx=50_000), 'not_prove')]


class RWLAcc(Decider):
    """busycoq's RWLAcc (ccz181078/busycoq, branch BB6, RWLAcc.v) ported to Python for any alphabet (tools/deciders/rwlacc.py).
    Claim only: the original is proved correct in Coq, this port is not; a verdict is cross-checked by replaying the induction step
    (instance i -> instance i+1 of the generalised configuration) on the real machine, which is a sanity check, not a proof."""
    name = 'rwlacc'; version = rwlacc.VERSION; kind = 'claim'
    def run(self, string, bsz=4, bmaxT=3200, mnc=0, T=1_000_000, secs=10, **kw):
        return rwlacc.decide(string, bsz=bsz, bmaxT=bmaxT, mnc=mnc, T=T, secs=secs)
    def selftests(self):
        return [Case('right-mover is claimed non-halting (bsz 1)', RIGHT_MOVER, dict(bsz=1, secs=5), 'prove'),
                Case('random machine claimed non-halting (bsz 2)', CTL_POSITIVE, dict(bsz=2, secs=5), 'prove'),
                Case('machine halting at once is not claimed', HALT_AT_ONCE, dict(bsz=2, secs=5), 'not_prove'),
                Case('machine halting after 2 steps is not claimed', HALT_AFTER_TWO, dict(bsz=1, secs=5), 'not_prove'),
                Case('a halter (halts after 3,398,524,063 steps) is not claimed', controls.HALTS_3E9, dict(bsz=2, secs=5), 'not_prove'),
                Case('a halter (halts after 3,398,524,063 steps) is not claimed (bsz 4)', controls.HALTS_3E9, dict(bsz=4, secs=5), 'not_prove')]


class BDFA(_CertDecider):
    name = 'bdfa'; version = bdfa.VERSION + '+' + checkers.CHECKERS['blockdfa_tag'].VERSION
    def available(self):
        import shutil
        return (bool(shutil.which('g++')), 'needs g++')
    def run(self, string, **kw):
        return _prove_and_check(bdfa, string, kw)
    def corruptions(self, string, cert):
        out = []
        c = copy.deepcopy(cert); c['tuples'] = [t for t in c['tuples'] if t != [0, 0, 0, 0]]; out.append(('start tuple removed', c))
        c = copy.deepcopy(cert); c['edgesL'] = [e for e in c['edgesL'] if e[:2] != [0, 0]]; out.append(('left blank loop removed', c))
        c = copy.deepcopy(cert); c['edgesR'] = []; out.append(('right edge table emptied', c))
        c = copy.deepcopy(cert); c['tags'][0] = 1; out.append(('blank symbol tagged', c))
        c = copy.deepcopy(cert); c['blocks'] = c['blocks'][:1]; c['tags'] = c['tags'][:1]; out.append(('symbol table truncated', c))
        c = copy.deepcopy(cert); c['b'] += 1; out.append(('block size changed', c))
        c = copy.deepcopy(cert); c['tuples'] = []; out.append(('empty tuple set', c))
        if cert['tag']:
            c = copy.deepcopy(cert); c['tag'] = 0; out.append(('tag function changed', c))
        return out
    def selftests(self):
        r = lambda s: dict(rung=s)
        return [Case('right-mover is proved (untagged)', RIGHT_MOVER, r('1,2,1,2,0,2,1,2,0,0,0,800,12000,0'), 'prove'),
                Case('right-mover is proved (writer and visit tags, mirrored)', RIGHT_MOVER, r('1,2,1,2,0,2,1,2,0,0,6,800,12000,1'), 'prove'),
                Case('machine halting at once is not proved', HALT_AT_ONCE, r('1,1,1,1,1,1,1,1,1,0,6,800,12000,0'), 'not_prove'),
                Case('machine halting after 2 steps is not proved', HALT_AFTER_TWO, r('2,1,1,1,1,1,1,1,1,0,2,800,12000,0'), 'not_prove'),
                Case('a halter (halts after 3,398,524,063 steps) is not proved', controls.HALTS_3E9, r('2,3,1,3,1,3,1,3,1,0,31,3000,40000,0'), 'not_prove')]


class BDFA2(_CertDecider):
    name = 'bdfa2'; version = bdfa2.VERSION + '+' + checkers.CHECKERS['blockdfa_reg'].VERSION
    def available(self):
        import shutil
        return (bool(shutil.which('g++')), 'needs g++')
    def run(self, string, **kw):
        return _prove_and_check(bdfa2, string, kw)
    def corruptions(self, string, cert):
        out = []
        c = copy.deepcopy(cert); c['tuples'] = [t for t in c['tuples'] if t != [0, 0, 0, 0, 0]]; out.append(('start tuple removed', c))
        c = copy.deepcopy(cert); c['edgesL'] = [e for e in c['edgesL'] if e[:2] != [0, 0]]; out.append(('left blank loop removed', c))
        c = copy.deepcopy(cert); c['edgesR'] = []; out.append(('right edge table emptied', c))
        c = copy.deepcopy(cert); c['tags'][0] = 1; out.append(('blank symbol tagged', c))
        c = copy.deepcopy(cert); c['blocks'] = c['blocks'][:1]; c['tags'] = c['tags'][:1]; out.append(('symbol table truncated', c))
        c = copy.deepcopy(cert); c['b'] += 1; out.append(('block size changed', c))
        c = copy.deepcopy(cert); c['tuples'] = []; out.append(('empty tuple set', c))
        c = copy.deepcopy(cert); c['rung'] = c['rung'] + ' rg=1'; out.append(('head register rule changed', c))
        return out
    def selftests(self):
        r = lambda s: dict(rung=s)
        return [Case('right-mover is proved', RIGHT_MOVER, r('b=1 Ln=2 Lm=1 La=2 Rn=2 Rm=1 Ra=2 wd=1 vm=2 rg=0'), 'prove'),
                Case('right-mover is proved (register, second counter, mirrored)', RIGHT_MOVER, r('b=1 Ln=2 Lm=1 La=2 Rn=2 Rm=1 Ra=2 wd=2 vm=3 ev=7 ex=5 rg=8 um=2 ue=3 bag=5 mir=1'), 'prove'),
                Case('machine halting at once is not proved', HALT_AT_ONCE, r('b=1 Ln=1 Lm=1 La=1 Rn=1 Rm=1 Ra=1 vm=3'), 'not_prove'),
                Case('machine halting after 2 steps is not proved', HALT_AFTER_TWO, r('b=2 Ln=1 Lm=1 La=1 Rn=1 Rm=1 Ra=1 ev=6 rg=2'), 'not_prove'),
                Case('a halter (halts after 3,398,524,063 steps) is not proved', controls.HALTS_3E9, r('b=1 Ln=3 Lm=2 La=4 Rn=3 Rm=2 Ra=4 ev=7 bag=5 S=3000 T=40000'), 'not_prove')]


class BDFA3(BDFA2):
    name = 'bdfa3'; version = bdfa3.VERSION + '+' + checkers.CHECKERS['blockdfa_mem'].VERSION
    def run(self, string, **kw):
        return _prove_and_check(bdfa3, string, kw)
    def corruptions(self, string, cert):
        out = [x for x in super().corruptions(string, cert) if x[0] != 'head register rule changed']
        c = copy.deepcopy(cert); c['rung'] = c['rung'] + ' rg=3 rg2=0 gf=0'; out.append(('head register rule changed', c))
        return out
    def selftests(self):
        r = lambda s: dict(rung=s)
        return [Case('right-mover is proved', RIGHT_MOVER, r('b=1 Ln=2 Lm=1 La=2 Rn=2 Rm=1 Ra=2 wd=1 vm=2 rg=0'), 'prove'),
                Case('right-mover is proved (register stored in tags, whole-tape parity, mirrored)', RIGHT_MOVER, r('b=1 Ln=2 Lm=1 La=2 Rn=2 Rm=1 Ra=2 wd=2 vm=3 ev=7 ex=5 rg=2 gf=1 um=2 ue=3 bag=5 mir=1'), 'prove'),
                Case('machine halting at once is not proved', HALT_AT_ONCE, r('b=1 Ln=1 Lm=1 La=1 Rn=1 Rm=1 Ra=1 vm=3 ex=5 gf=1'), 'not_prove'),
                Case('machine halting after 2 steps is not proved', HALT_AFTER_TWO, r('b=2 Ln=1 Lm=1 La=1 Rn=1 Rm=1 Ra=1 ev=6 rg=2 ex=5'), 'not_prove'),
                Case('a halter (halts after 3,398,524,063 steps) is not proved', controls.HALTS_3E9, r('b=1 Ln=3 Lm=2 La=4 Rn=3 Rm=2 Ra=4 ev=7 ex=5 rg=26 bag=5 S=3000 T=40000'), 'not_prove')]


class BDFA4(BDFA2):
    name = 'bdfa4'; version = bdfa4.VERSION + '+' + checkers.CHECKERS['blockdfa_pds'].VERSION
    def run(self, string, **kw):
        return _prove_and_check(bdfa4, string, kw)
    def corruptions(self, string, cert):
        out = []
        c = copy.deepcopy(cert); c['nfa'] = [t for t in c['nfa'] if t != [0, 0, 0]]; out.append(('blank tail loop removed', c))
        c = copy.deepcopy(cert); c['nfa'] = []; out.append(('NFA emptied', c))
        c = copy.deepcopy(cert); c['edges'] = [e for e in c['edges'] if e[:2] != [0, 0]]; out.append(('DFA blank loop removed', c))
        c = copy.deepcopy(cert); c['nodes'] = [0] * len(c['nodes']); out.append(('control nodes erased', c))
        c = copy.deepcopy(cert); c['tags'][0] = 1; out.append(('blank symbol tagged', c))
        c = copy.deepcopy(cert); c['blocks'] = c['blocks'][:1]; c['tags'] = c['tags'][:1]; out.append(('symbol table truncated', c))
        c = copy.deepcopy(cert); c['b'] += 1; out.append(('block size changed', c))
        return out
    def selftests(self):
        r = lambda s: dict(rung=s)
        return [Case('right-mover is proved', RIGHT_MOVER, r('b=1 Ln=2 Lm=1 La=2 wd=1 vm=2'), 'prove'),
                Case('right-mover is proved (register, parity, mirrored)', RIGHT_MOVER, r('b=1 Ln=2 Lm=1 La=2 wd=2 vm=3 ev=7 ex=5 rg=2 gf=1 um=2 ue=3 bag=5 mir=1'), 'prove'),
                Case('machine halting at once is not proved', HALT_AT_ONCE, r('b=1 Ln=1 Lm=1 La=1 vm=3 ex=5 gf=1'), 'not_prove'),
                Case('machine halting after 2 steps is not proved', HALT_AFTER_TWO, r('b=2 Ln=1 Lm=1 La=1 ev=6 rg=2 ex=5'), 'not_prove'),
                Case('a halter (halts after 3,398,524,063 steps) is not proved', controls.HALTS_3E9, r('b=1 Ln=3 Lm=2 La=4 ev=7 ex=5 rg=26 bag=5 S=3000 T=60000'), 'not_prove')]


class BDFA5(BDFA4):
    name = 'bdfa5'; version = bdfa5.VERSION + '+' + checkers.CHECKERS['blockdfa_pds'].VERSION
    def run(self, string, **kw):
        return _prove_and_check(bdfa5, string, kw)
    def selftests(self):
        r = lambda s: dict(rung=s)
        return [Case('right-mover is proved (window of blocks)', RIGHT_MOVER, r('b=1 Ln=2 Lm=1 La=2 wd=1 vm=2 wn=3 lf=1'), 'prove'),
                Case('right-mover is proved (window of runs, mirrored)', RIGHT_MOVER, r('b=1 Ln=2 Lm=1 La=2 wd=2 vm=3 ex=5 rg=3 bag=5 pm=2 wn=2 wr=1 wc=4 wi=3 lf=1 mir=1'), 'prove'),
                Case('machine halting at once is not proved', HALT_AT_ONCE, r('b=1 Ln=1 Lm=1 La=1 vm=3 ex=5 wn=4 wr=1'), 'not_prove'),
                Case('machine halting after 2 steps is not proved', HALT_AFTER_TWO, r('b=2 Ln=1 Lm=1 La=1 ev=6 rg=2 ex=5 wn=2 lf=1'), 'not_prove'),
                Case('a halter (halts after 3,398,524,063 steps) is not proved', controls.HALTS_3E9, r('b=1 Ln=3 Lm=2 La=4 ev=7 ex=5 rg=26 bag=5 wn=4 wr=1 wc=8 lf=1 S=3000 T=40000'), 'not_prove')]


class BDFA6(BDFA4):
    name = 'bdfa6'; version = bdfa6.VERSION + '+' + checkers.CHECKERS['blockdfa_pds'].VERSION
    def run(self, string, **kw):
        return _prove_and_check(bdfa6, string, kw)
    def selftests(self):
        r = lambda s: dict(rung=s)
        return [Case('right-mover is proved (late start)', RIGHT_MOVER, r('b=1 Ln=2 Lm=1 La=2 wd=1 vm=2 st=500'), 'prove'),
                Case('right-mover is proved (late start, block phase, folding, mirrored)', RIGHT_MOVER, r('b=2 ph=1 st=100 fo=5 fk=2 Ln=2 Lm=1 La=2 wd=2 vm=3 ex=5 rg=3 mir=1'), 'prove'),
                Case('machine halting at once is not proved', HALT_AT_ONCE, r('b=1 Ln=1 Lm=1 La=1 vm=3 ex=5 st=100'), 'not_prove'),
                Case('machine halting after 2 steps is not proved', HALT_AFTER_TWO, r('b=1 Ln=1 Lm=1 La=1 ev=6 rg=2 ex=5 st=1'), 'not_prove'),
                Case('a halter (halts after 3,398,524,063 steps) is not proved', controls.HALTS_3E9, r('b=1 Ln=3 Lm=2 La=4 ev=7 ex=5 rg=26 bag=5 st=100000 S=3000 T=40000'), 'not_prove')]


class Inductive(_CertDecider):
    """Loop rules + round map (tools/ind/ind.cpp).  Also certifies halting (d['halts']), which this contract does not call a proof."""
    name = 'ind'; version = ind.VERSION + '+' + checkers.CHECKERS['ind'].VERSION
    def run(self, string, **kw):
        d = ind.decide(string, **kw)
        if d['result'] == 'PROVED_NONHALT':
            ok, msg = self.check(string, d['cert'])
            d['check'] = {'ok': ok, 'msg': msg}
            if not ok:
                d['result'] = 'CERTIFICATE_REJECTED'
        return d
    def corruptions(self, string, cert):
        lines = cert['text'].splitlines()
        def edit(f):
            return {'kind': 'ind', 'text': '\n'.join(x for x in map(f, lines) if x is not None) + '\n'}
        def bump_delta(x):
            if not x.startswith('rule '):
                return x
            return ' '.join(':'.join(t.split(':')[:-1] + [str(int(t.split(':')[-1]) + 1)]) if ':v:' in t else t for t in x.split(' '))
        def bump_image(x):
            if x.startswith('entry ') and 'HALT' not in x:
                head, nums = x.rsplit('|', 1)
                A, C, ymin = nums.split()
                return '%s| %s %d %s' % (head, A, int(C) + 1, ymin)
            return x
        return [('every rule delta raised by one', edit(bump_delta)), ('every map image shifted by one', edit(bump_image)),
                ('all map entries removed', edit(lambda x: None if x.startswith('entry ') else x)),
                ('closed-set statement removed', edit(lambda x: None if x.startswith('closed_map') else x))]
    def selftests(self):
        return [Case('closed round map is found (1 loop rule)', '1RB3LA4LB1RA5LB0RB_2LA1LA3LA3RB2LB---', {}, 'prove'),
                Case('a machine halting after 19 rounds is not proved', '1RB3RA---1LA4RB3RB_2LB3RB1LB4LA5LB1LA', {}, 'not_prove'),
                Case('machine halting at once is not proved', HALT_AT_ONCE, {}, 'not_prove')]


REGISTRY = {d.name: d for d in (NGram(), RepWL(), RepWL3(), RepWLMod(), BlockDFA(), Backward(), CTL(), BlockCPSHist(), BlockCPS(), FAR(), Bouncer(), RuleSet(), WFAR(), LigockiCPS(), LigockiCTL(), LigockiMacro(), AccelK(), RWLAcc(), BDFA(), BDFA2(), BDFA3(), BDFA4(), BDFA5(), BDFA6(), Inductive())}


def positive(result):
    return result in ('PROVED_NONHALT', 'CLAIMED_NONHALT')
