"""Independent checker for RULE-SET certificates (kind 'ruleset').  Shares no code with bouncer_check.py or any search.

A rule-set certificate proves non-halting by induction with LEMMAS.  It generalises the bouncer certificate (bouncer_check.py):
exponents are affine forms over several natural-number parameters, and proved rules may be used (and iterated) inside later proofs.

Objects.
  form      an affine form  c + sum k_i * x_i  over parameter names, written as a string such as "2*n+3", "s-1", "7".
  item      an int (one cell) or {"w": [cells], "e": form}  (the word w, read outward from the head, repeated e times).
  config    {"q": state, "h": head symbol, "L": [items], "R": [items]}; L and R are the half tapes read OUTWARD from the head;
            everything beyond the listed items is blank.  The whole tape is described (no context).
  rule      {"name", "params": {name: lo}, "lhs": config, "rhs": config, "ind": param name or null,
             "proof": [hints]            (no induction)
             "base": [hints], "step": [hints]   (induction on ind)}
  hint      {"rule": name, "sigma": {param: form}}: "now apply this lemma with these values".
Statement of a rule: for every assignment of its parameters with x >= lo_x, the machine started in lhs reaches rhs, never reading a
halting transition.  Parameters are natural numbers.

Verification of one derivation (start config, target config, hint list, context lo, available rules).
  Both configs are normalised.  Repeat: if the next hint's instantiated lhs equals the current config (normal form), replace the config by
  the instantiated rhs and consume the hint; else if the current config equals the target and all hints are used, accept; else make one
  machine step (below).  A step budget bounds the work.  Everything is exact: a step is a real machine step, a chain-rule crossing, or a
  peeled copy; a hint application is a proved lemma.
  Lemma application: the rule must come EARLIER in the list (or be the rule being proved, see induction).  Every parameter x gets a form
  sigma(x) that must be provably >= lo_x in the current context (all context parameters are >= their lo).  lhs and rhs are instantiated by the
  same simultaneous substitution.
  Provable non-negativity of a form: every coefficient >= 0 and c + sum k_i*lo_i >= 0 (sufficient, never over-claims).
Induction (rule with "ind": s).  Statement P(s) for all s >= lo_s (all other parameters universally quantified).  BASE: the derivation is made
  with s = lo_s substituted; the rule itself may not be used.  STEP: the derivation is made for s >= lo_s + 1 (context lo of s raised by one); the
  rule itself may be used, at any instantiation with sigma(s) <= s - 1 (provable) and sigma(s) >= lo_s, which is the induction hypothesis.
  Strong induction on s, so P(s) holds for all s >= lo_s.
Chain rule and normal form: as in bouncer_check.py, with affine forms (block exponents must be provably >= 0 everywhere; a block is crossed by
  groups of g copies when g divides every coefficient of its exponent; peeling a copy needs the exponent provably >= 1).
Top level.  cert = {"kind": "ruleset", "mirror", "rules": [...], "top": rule (no "ind"), "T0"}.  top.lhs has parameters top.params; S(p) means
  top.lhs under p.  (1) BASE: from the blank tape in state A exactly T0 machine steps (no halt) give top.lhs with every parameter at its lo.
  (2) top is proved like a rule, and top.rhs must equal top.lhs with the parameters of top.lhs shifted: top.shift gives for each parameter the
  form of its new value, e.g. {"n": "n+1"}; this is checked by normal forms.  Induction: S(lo) reached; S(p) reaches S(shift p) with shift p >= lo.
  So the run never halts.
"""
import sys, os, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import tm
VERSION = 'ruleset_check-1'
GROUP_MAX = 6


class Fail(Exception):
    pass


# ---------- affine forms: (c, ((name, coef), ...)) ----------
def lin(c=0, terms=None):
    t = tuple(sorted((n, k) for n, k in (terms or {}).items() if k != 0))
    return (int(c), t)


def l_parse(s):
    if isinstance(s, int):
        return lin(s)
    s = str(s).replace(' ', '')
    if not s:
        raise Fail('empty form')
    c = 0; terms = {}
    for m in re.finditer(r'([+-]?)([^+-]+)', s):
        sign = -1 if m.group(1) == '-' else 1
        tok = m.group(2)
        if re.fullmatch(r'\d+', tok):
            c += sign * int(tok)
        else:
            mm = re.fullmatch(r'(?:(\d+)\*)?([A-Za-z_][A-Za-z_0-9]*)', tok)
            if not mm:
                raise Fail('bad form %r' % s)
            terms[mm.group(2)] = terms.get(mm.group(2), 0) + sign * int(mm.group(1) or 1)
    if re.sub(r'[+\-]?[^+-]+', '', s):
        raise Fail('bad form %r' % s)
    return lin(c, terms)


def l_add(a, b):
    t = dict(a[1])
    for n, k in b[1]:
        t[n] = t.get(n, 0) + k
    return lin(a[0] + b[0], t)


def l_scale(a, k):
    return lin(a[0] * k, {n: c * k for n, c in a[1]})


def l_sub(a, b):
    return l_add(a, l_scale(b, -1))


def l_subst(a, m):
    out = lin(a[0])
    for n, k in a[1]:
        out = l_add(out, l_scale(m[n] if n in m else lin(0, {n: 1}), k))
    return out


def l_is_const(a):
    return not a[1]


def l_nonneg(a, lo):
    if any(k < 0 for _, k in a[1]):
        return False
    try:
        return a[0] + sum(k * lo[n] for n, k in a[1]) >= 0
    except KeyError:
        return False


def l_val(a, env):
    return a[0] + sum(k * env[n] for n, k in a[1])


# ---------- items, configs ----------
def _root(w):
    n = len(w)
    for p in range(1, n):
        if n % p == 0 and w == w[:p] * (n // p):
            return w[:p]
    return w


def _rule(H, lo):
    """First applicable normalisation rule for the half tape H (items: int or (w, form)); None if in normal form."""
    for x in H:
        if not isinstance(x, int) and not l_nonneg(x[1], lo):
            raise Fail('a block exponent is not provably non-negative')
    if H:
        x = H[-1]
        if (isinstance(x, int) and x == 0) or (not isinstance(x, int) and not any(x[0])):
            return H[:-1]
    for i, x in enumerate(H):
        if not isinstance(x, int):
            w, e = x
            if l_is_const(e):
                return H[:i] + list(w) * e[0] + H[i + 1:]
            r = _root(w)
            if r != w:
                return H[:i] + [(r, l_scale(e, len(w) // len(r)))] + H[i + 1:]
    for i in range(len(H) - 1):
        x, y = H[i], H[i + 1]
        if not isinstance(x, int) and not isinstance(y, int) and x[0] == y[0]:
            return H[:i] + [(x[0], l_add(x[1], y[1]))] + H[i + 2:]
    for i, x in enumerate(H):
        if isinstance(x, int):
            continue
        w, e = x; l = len(w)
        nxt = H[i + 1:i + 1 + l]
        if len(nxt) == l and all(isinstance(c, int) for c in nxt) and tuple(nxt) == w:
            return H[:i] + [(w, l_add(e, lin(1)))] + H[i + 1 + l:]
        if i >= l:
            prv = H[i - l:i]
            if all(isinstance(c, int) for c in prv) and tuple(prv) == w:
                return H[:i - l] + [(w, l_add(e, lin(1)))] + H[i + 1:]
    return None


def _norm(H, lo):
    H = list(H)
    while True:
        N = _rule(H, lo)
        if N is None:
            return tuple(H)
        H = N


def _traverse(T, word, q, d):
    cells = list(word); p = len(cells); pos = 0
    seen = set()
    while True:
        if pos < 0:
            return ('near', tuple(cells), q)
        if pos >= p:
            return ('far', tuple(cells), q)
        k = (q, pos, tuple(cells))
        if k in seen:
            return ('loop',)
        seen.add(k)
        r = T[(q, cells[pos])]
        if r is None:
            return ('halt',)
        w, dd, q2 = r
        cells[pos] = w
        pos += dd * d
        q = q2


def _step(T, cfg, lo):
    q, h, L, R = cfg
    r = T[(q, h)]
    if r is None:
        raise Fail('a halting transition is reached')
    w, d, q2 = r
    behind, ahead = (list(L), list(R)) if d == 1 else (list(R), list(L))
    behind = [w] + behind
    for _ in range(100):
        if not ahead:
            hn = 0; break
        x = ahead[0]
        if isinstance(x, int):
            hn = x; ahead = ahead[1:]; break
        wd, e = x
        if _traverse(T, wd, q2, d)[0] == 'halt':
            raise Fail('a halting transition is reached inside a repeated block')
        crossed = None
        for g in range(1, GROUP_MAX + 1):
            if any(k % g for _, k in e[1]):
                continue
            res = _traverse(T, wd * g, q2, d)
            if res[0] == 'far' and res[2] == q2 and e[0] % g == 0:
                crossed = (tuple(reversed(res[1])), lin(e[0] // g, {n: k // g for n, k in e[1]}))
                break
        if crossed is not None:
            behind = [crossed] + behind
            ahead = ahead[1:]
            continue
        e1 = l_sub(e, lin(1))
        if not l_nonneg(e1, lo):
            raise Fail('cannot peel a copy: the block may be empty')
        ahead = list(wd[1:]) + [(wd, e1)] + ahead[1:]
        hn = wd[0]
        break
    else:
        raise Fail('too many consecutive blocks')
    nL, nR = (behind, ahead) if d == 1 else (ahead, behind)
    return (q2, hn, _norm(nL, lo), _norm(nR, lo))


# ---------- parsing ----------
def _parse_half(items):
    out = []
    for x in items:
        if isinstance(x, int):
            if not 0 <= x <= 5:
                raise Fail('bad cell')
            out.append(x)
        else:
            w = tuple(int(c) for c in x['w'])
            if not w or any(not 0 <= c <= 5 for c in w):
                raise Fail('bad block')
            out.append((w, l_parse(x['e'])))
    return out


def _parse_cfg(c):
    q = int(c['q']); h = int(c['h'])
    if q not in (0, 1) or not 0 <= h <= 5:
        raise Fail('bad config')
    return (q, h, _parse_half(c['L']), _parse_half(c['R']))


def _subst_half(H, m):
    return [x if isinstance(x, int) else (x[0], l_subst(x[1], m)) for x in H]


def _inst(cfg, m, lo):
    q, h, L, R = cfg
    return (q, h, _norm(_subst_half(L, m), lo), _norm(_subst_half(R, m), lo))


def _norm_cfg(cfg, lo):
    return (cfg[0], cfg[1], _norm(cfg[2], lo), _norm(cfg[3], lo))


# ---------- derivations ----------
def _derive(T, start, target, hints, lo, rules, self_rule, self_s, max_steps):
    """Prove start ->* target with the hints.  rules: dict name -> parsed rule (earlier ones).  self_rule: parsed rule usable by induction
    (with measure parameter self_s) or None."""
    cfg = _norm_cfg(start, lo)
    target = _norm_cfg(target, lo)
    hi = 0
    for _ in range(max_steps):
        if hi < len(hints):
            hint = hints[hi]
            name = hint['rule']
            if self_rule is not None and name == self_rule['name']:
                R = self_rule; ind = True
            elif name in rules:
                R = rules[name]; ind = False
            else:
                raise Fail('hint uses an unknown or later rule %r' % name)
            sig = {k: l_parse(v) for k, v in hint['sigma'].items()}
            if set(sig) != set(R['params']):
                raise Fail('hint for %s must give exactly the parameters %s' % (name, sorted(R['params'])))
            for x, f in sig.items():
                if not l_nonneg(l_sub(f, lin(R['params'][x])), lo):
                    raise Fail('hint %s: parameter %s may be below its lower bound' % (name, x))
            if ind:
                s = R['ind']
                if not l_nonneg(l_sub(l_sub(lin(0, {s: 1}), lin(1)), sig[s]), lo):
                    raise Fail('self application: the induction parameter does not provably decrease')
            if cfg == _inst(R['lhs'], sig, lo):
                cfg = _inst(R['rhs'], sig, lo)
                hi += 1
                continue
        elif cfg == target:
            return
        if cfg == target and hi == len(hints):
            return
        cfg = _step(T, cfg, lo)
    raise Fail('target not reached within %d derivation steps' % max_steps)


def _parse_rule(r):
    params = {str(k): int(v) for k, v in r['params'].items()}
    if any(v < 0 for v in params.values()):
        raise Fail('negative lower bound')
    ind = r.get('ind')
    if ind is not None and ind not in params:
        raise Fail('induction parameter is not a parameter')
    return {'name': r['name'], 'params': params, 'lhs': _parse_cfg(r['lhs']), 'rhs': _parse_cfg(r['rhs']), 'ind': ind, 'raw': r}


def _prove_rule(T, R, rules, max_steps):
    raw = R['raw']
    lo = dict(R['params'])
    if R['ind'] is None:
        _derive(T, R['lhs'], R['rhs'], raw.get('proof', []), lo, rules, None, None, max_steps)
        return
    s = R['ind']
    m = {s: lin(lo[s])}
    lo_b = {k: v for k, v in lo.items() if k != s}
    _derive(T, (R['lhs'][0], R['lhs'][1], _subst_half(R['lhs'][2], m), _subst_half(R['lhs'][3], m)),
            (R['rhs'][0], R['rhs'][1], _subst_half(R['rhs'][2], m), _subst_half(R['rhs'][3], m)),
            raw.get('base', []), lo_b, rules, None, None, max_steps)
    lo_s = dict(lo); lo_s[s] = lo[s] + 1
    _derive(T, R['lhs'], R['rhs'], raw.get('step', []), lo_s, rules, R, s, max_steps)


def check(string, cert, max_T0=5_000_000, max_steps=20_000):
    """Return (ok, message, stats)."""
    try:
        if cert.get('kind') != 'ruleset':
            return False, 'unknown certificate kind', {}
        s = tm.validate(string)
        if cert.get('mirror'):
            s = s.translate(str.maketrans('LR', 'RL'))
        T = tm.parse(s)
        rules = {}
        for raw in cert['rules']:
            R = _parse_rule(raw)
            if R['name'] in rules or R['name'] == 'top':
                raise Fail('duplicate rule name')
            _prove_rule(T, R, rules, max_steps)
            rules[R['name']] = R
        top = _parse_rule(dict(cert['top'], name='top', ind=None))
        _prove_rule(T, top, rules, max_steps)
        lo = dict(top['params'])
        shift = {k: l_parse(v) for k, v in cert['top']['shift'].items()}
        if set(shift) != set(lo):
            raise Fail('shift must give every top parameter')
        for k, f in shift.items():
            if not l_nonneg(l_sub(f, lin(lo[k])), lo):
                raise Fail('shifted parameter may leave its domain')
        if _inst(top['lhs'], shift, lo) != _norm_cfg(top['rhs'], lo):
            raise Fail('top.rhs is not top.lhs with the shifted parameters')
        # base case: the real machine from the blank tape
        T0 = int(cert['T0'])
        q, h, L, R = top['lhs']
        if not 0 <= T0 <= max_T0:
            return False, 'bad T0', {}
        tape = {}; pos = 0; st = 0
        for _ in range(T0):
            a = tape.get(pos, 0)
            r = T[(st, a)]
            if r is None:
                return False, 'the machine halts before step T0', {}
            tape[pos] = r[0]; pos += r[1]; st = r[2]
        if st != q or tape.get(pos, 0) != h:
            return False, 'at step T0 the state or head symbol differs from top.lhs', {}

        def expand(H):
            out = []
            for x in H:
                if isinstance(x, int):
                    out.append(x)
                else:
                    out.extend(x[0] * l_val(x[1], lo))
            return out
        lo_ = min([pos] + list(tape)); hi_ = max([pos] + list(tape))
        left = [tape.get(pos - 1 - i, 0) for i in range(pos - lo_)]
        right = [tape.get(pos + 1 + i, 0) for i in range(hi_ - pos)]
        strip = lambda v: v[:max((i + 1 for i, c in enumerate(v) if c), default=0)]
        if strip(left) != strip(expand(L)) or strip(right) != strip(expand(R)):
            return False, 'at step T0 the tape differs from S(lo)', {}
        return True, 'ruleset proved: %d rules, S(lo) reached at step %d, mirror=%s' % (len(rules), T0, bool(cert.get('mirror'))), {'T0': T0, 'rules': len(rules)}
    except Fail as e:
        return False, 'derivation failed: %s' % (e,), {}
    except (KeyError, ValueError, TypeError, IndexError, AttributeError) as e:
        return False, 'malformed certificate: %s' % (e,), {}
