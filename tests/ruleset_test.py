#!/usr/bin/env python3
"""Tests for the rule-set decider (tools/deciders/ruleset.py) and its independent checker (ruleset_check.py).  Imported by tests/run.py (group ruleset_group) or run directly.

 1. REGRESSION: every certificate of the older single-parameter bouncer decider found on random 2-state 6-symbol machines is accepted by the rule-set checker
    (a rule-set certificate with no rules is a bouncer certificate)
 2. LIST: the stored certificates (list/ruleset_certs/c<id>.json) of the list machines are accepted again by the checker; a sample is re-found by the search
 3. SEMANTICS: every rule (and the top rule) of a sample of certificates is run on the REAL machine for concrete parameter values: from lhs the machine reaches
    exactly rhs without halting
 4. CORRUPTION: each of the following changes to a good certificate is rejected: rhs of a rule changed, a hint removed, hint instantiated below its lower bound,
    hint instantiated so that lhs no longer matches, induction removed from a rule that calls itself, self call that does not decrease the measure,
    rule order reversed, T0 changed, top shift changed, a rule deleted
 5. TRANSPLANT: certificates applied to mutants of their machine that halt within 2e5 steps are rejected
 6. SOUNDNESS corpus: random machines, every certificate found is accepted; no machine that halts within 2e5 steps is proved
"""
import os, sys, json, copy, glob, random, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
for sub in ('../tools', '../tools/deciders'):
    sys.path.insert(0, os.path.join(HERE, sub))
import tm, bouncer, bouncer_check, ruleset, ruleset_check as rc
from repwl3_test import rnd, halts_within


def load_certs():
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, 'list', 'ruleset_certs', 'c*.json'))):
        out[int(os.path.basename(f)[1:-5])] = json.load(open(f))
    return out


def bouncer_to_ruleset(cert):
    def item(x):
        if isinstance(x, int): return x
        a, b = x['a'], x['b']
        e = (('%d*n' % a) if a else '') + (('+%d' % b if b >= 0 else '%d' % b) if (b or not a) else '')
        return {'w': x['w'], 'e': e.lstrip('+')}
    sh = lambda H: [x if isinstance(x, int) else dict(x, b=x['b'] + x['a']) for x in H]
    c = lambda L, R: {'q': cert['q'], 'h': cert['h'], 'L': [item(x) for x in L], 'R': [item(x) for x in R]}
    return {'kind': 'ruleset', 'mirror': cert['mirror'], 'rules': [], 'T0': cert['T0'],
            'top': {'params': {'n': cert['n0']}, 'lhs': c(cert['L'], cert['R']), 'rhs': c(sh(cert['L']), sh(cert['R'])), 'shift': {'n': 'n+1'}, 'proof': []}}


def expand(half, env):
    out = []
    for x in half:
        if isinstance(x, int): out.append(x)
        else: out.extend(list(x['w']) * rc.l_val(rc.l_parse(x['e']), env))
    return out


def run_rule(T, rule, env, cap=200_000):
    """Real machine from rule.lhs(env): steps until the tape is exactly rule.rhs(env) (state, head, both half tapes), or None."""
    L = expand(rule['lhs']['L'], env); R = expand(rule['lhs']['R'], env)
    L2 = expand(rule['rhs']['L'], env); R2 = expand(rule['rhs']['R'], env)
    tape = {0: rule['lhs']['h']}
    for i, c in enumerate(L): tape[-1 - i] = c
    for i, c in enumerate(R): tape[1 + i] = c
    pos = 0; q = rule['lhs']['q']
    def same():
        if q != rule['rhs']['q'] or tape.get(pos, 0) != rule['rhs']['h']: return False
        want = {}
        for i, c in enumerate(L2):
            if c: want[pos - 1 - i] = c
        for i, c in enumerate(R2):
            if c: want[pos + 1 + i] = c
        if rule['rhs']['h']: want[pos] = rule['rhs']['h']
        have = {k: v for k, v in tape.items() if v}
        return have == want
    for t in range(cap):
        if same(): return t
        r = T[(q, tape.get(pos, 0))]
        if r is None: return None
        tape[pos] = r[0]; pos += r[1]; q = r[2]
    return None


def semantics(string, cert, per_rule=6, cap=200_000, rng=None):
    rng = rng or random.Random(1)
    s = string.translate(str.maketrans('LR', 'RL')) if cert['mirror'] else string
    T = tm.parse(s); bad = 0; n = 0
    for rule in cert['rules'] + [cert['top']]:
        ps = rule['params']; names = sorted(ps)
        combos = list(itertools.product(*[range(ps[k], ps[k] + 3) for k in names])); rng.shuffle(combos)
        for vals in combos[:per_rule]:
            env = dict(zip(names, vals))
            if run_rule(T, rule, env, cap) is None:
                # too slow is not a failure of the rule; count only when the machine halts or leaves the target (cap large enough for these sizes)
                bad += 1
            n += 1
    return bad, n


def corruptions(cert):
    out = []
    rules = cert['rules']; top = cert['top']
    ind = [i for i, r in enumerate(rules) if r.get('ind')]
    # rhs of a rule changed (a cell value)
    for i in (0, len(rules) - 1):
        c = copy.deepcopy(cert); r = c['rules'][i]
        side = 'R' if r['rhs']['R'] else 'L'
        done = False
        for j, x in enumerate(r['rhs'][side]):
            if isinstance(x, int): r['rhs'][side][j] = (x + 1) % 6; done = True; break
        if not done:
            r['rhs'][side][0]['e'] = r['rhs'][side][0]['e'] + '+1'
        out.append(('rhs of rule %d changed' % i, c))
    # a hint removed from the top proof / from a rule
    if top['proof']:
        c = copy.deepcopy(cert); c['top']['proof'] = c['top']['proof'][1:]; out.append(('first hint of the top proof removed', c))
        c = copy.deepcopy(cert); h = c['top']['proof'][0]; k = [k for k in h['sigma'] if k != 'n'][0]; h['sigma'][k] = h['sigma'][k] + '+1'; out.append(('top hint instantiated with a wrong value', c))
        c = copy.deepcopy(cert); h = c['top']['proof'][0]; h['sigma']['s'] = '0'; out.append(('top hint with trip count 0', c))
        c = copy.deepcopy(cert); h = c['top']['proof'][0]; k = [k for k in h['sigma'] if k.startswith('u')][0]; h['sigma'][k] = '0-1'.replace('0-1', '-1') if False else '0'; out.append(('top hint below a lower bound (drain 0)', c))
    if ind:
        i = ind[0]
        c = copy.deepcopy(cert); c['rules'][i]['ind'] = None; c['rules'][i]['proof'] = c['rules'][i]['step']; out.append(('induction removed from a rule that calls itself', c))
        c = copy.deepcopy(cert); st = c['rules'][i]['step']; st[-1]['sigma']['s'] = 's'; out.append(('self call does not decrease the measure', c))
        c = copy.deepcopy(cert); st = c['rules'][i]['step']; st[-1]['sigma']['s'] = 's+1'; out.append(('self call increases the measure', c))
        c = copy.deepcopy(cert); c['rules'][i]['step'] = c['rules'][i]['step'][:-1]; out.append(('self call removed from the step case', c))
        c = copy.deepcopy(cert); c['rules'][i]['params']['s'] = 1; out.append(('lower bound of the induction parameter raised (base case then differs)', c))
    c = copy.deepcopy(cert); c['rules'] = c['rules'][::-1]; out.append(('rule order reversed', c))
    c = copy.deepcopy(cert); c['T0'] = c['T0'] + 1; out.append(('T0 + 1', c))
    c = copy.deepcopy(cert); c['top']['shift'] = {'n': 'n+2'}; out.append(('top shift n+2', c))
    c = copy.deepcopy(cert); c['rules'] = c['rules'][1:]; out.append(('first rule deleted', c))
    c = copy.deepcopy(cert); c['mirror'] = not c['mirror']; out.append(('mirror flag flipped', c))
    return out


def mutants(rng, s, want=6, tries=400):
    """Mutants of s (one table entry changed) that halt within 2e5 steps."""
    cells = s.split('_'); out = []
    flat = [(q, i) for q in range(2) for i in range(6)]
    for _ in range(tries):
        q, i = rng.choice(flat)
        row = [cells[q][3 * j:3 * j + 3] for j in range(6)]
        row[i] = '---' if rng.random() < 0.3 else str(rng.randrange(6)) + rng.choice('LR') + rng.choice('AB')
        c2 = list(cells); c2[q] = ''.join(row); m = '_'.join(c2)
        try: m = tm.validate(m)
        except Exception: continue
        if m != s and halts_within(m, 200_000) is not None:
            out.append(m)
            if len(out) >= want: break
    return out


def ruleset_tests(check):
    rng = random.Random(20261110)
    # ---------------------------------------------------------------- 1
    n_b = n_ok = 0
    for _ in range(160):
        s = rnd(rng, 2, 6)
        try: s = tm.validate(s)
        except Exception: continue
        r = bouncer.decide(s, 30000, secs=2)
        if r['result'] != 'PROVED_NONHALT': continue
        n_b += 1
        n_ok += rc.check(s, bouncer_to_ruleset(r['cert']))[0] and bouncer_check.check(s, r['cert'])[0]
    check('ruleset 1: %d bouncer-1 certificates on random machines are all accepted by the rule-set checker' % n_b, n_b >= 15 and n_ok == n_b, '%d of %d' % (n_ok, n_b))
    # ---------------------------------------------------------------- 2
    certs = load_certs()
    acc = sum(rc.check(tm.from_list(i), c)[0] for i, c in certs.items())
    check('ruleset 2a: all %d stored list certificates are accepted by the checker' % len(certs), len(certs) >= 30 and acc == len(certs), '%d accepted' % acc)
    sample = sorted(certs)[::6][:6]
    refound = 0
    for i in sample:
        r = ruleset.decide(tm.from_list(i), 300000, secs=40)
        refound += r['result'] == 'PROVED_NONHALT'
    check('ruleset 2b: the search re-finds %d of %d sampled list machines' % (refound, len(sample)), refound == len(sample), '%d' % refound)
    # ---------------------------------------------------------------- 3
    bad = tot = 0
    for i in sorted(certs)[::4][:8]:
        b, n = semantics(tm.from_list(i), certs[i], per_rule=4, rng=rng); bad += b; tot += n
    check('ruleset 3: every rule of 8 certificates holds on the real machine for concrete parameters (%d instances)' % tot, bad == 0 and tot > 100, '%d failures' % bad)
    # ---------------------------------------------------------------- 4
    not_rej = []; total = 0
    for i in sorted(certs)[::3][:10]:
        for name, c in corruptions(certs[i]):
            total += 1
            if rc.check(tm.from_list(i), c)[0]: not_rej.append((i, name))
    check('ruleset 4: %d corrupted certificates are all rejected' % total, not not_rej and total > 100, str(not_rej[:6]))
    # ---------------------------------------------------------------- 5
    n_mut = n_rej = 0
    for i in sorted(certs)[::3][:12]:
        for m in mutants(rng, tm.from_list(i), want=5):
            n_mut += 1; n_rej += not rc.check(m, certs[i])[0]
    check('ruleset 5: certificates applied to %d mutants that halt are all rejected' % n_mut, n_mut >= 30 and n_rej == n_mut, '%d rejected' % n_rej)
    # ---------------------------------------------------------------- 6
    n_pr = n_acc = n_unsound = 0; n_try = 0
    for _ in range(200):
        s = rnd(rng, 2, 6)
        try: s = tm.validate(s)
        except Exception: continue
        n_try += 1
        r = ruleset.decide(s, 30000, secs=3)
        if r['result'] != 'PROVED_NONHALT': continue
        n_pr += 1; n_acc += rc.check(s, r['cert'])[0]
        n_unsound += halts_within(s, 200_000) is not None
    check('ruleset 6: random corpus (%d machines): %d proved, all accepted, none that halts' % (n_try, n_pr), n_pr > 0 and n_acc == n_pr and n_unsound == 0, '%d proved, %d accepted, %d unsound' % (n_pr, n_acc, n_unsound))


if __name__ == '__main__':
    fails = []
    def check(name, ok, detail=''):
        print(('PASS  ' if ok else 'FAIL  ') + name + ('' if ok else '  ' + detail));
        if not ok: fails.append(name)
    ruleset_tests(check)
    print('%d failed' % len(fails)); sys.exit(1 if fails else 0)
