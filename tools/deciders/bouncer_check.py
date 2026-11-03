"""Independent checker for BOUNCER certificates (kind 'bouncer').  Shares no code with bouncer.py.

A bouncer is a machine whose tape is, at a recurring moment, a few literal cells and some PERIODIC REGIONS whose lengths grow
by a fixed number of periods every time the head sweeps across the tape.  The certificate is an induction proof.

Certificate: mirror (verify the left/right mirrored machine), n0, T0, and a symbolic configuration S(n):
    q (state number), h (head symbol), L and R (the two half-tapes, read OUTWARD from the head), each a list of items:
      an int c              one cell
      {w: [...], a, b}      the word w (read outward) repeated a*n + b times
  everything beyond the listed items is blank.  n is a natural number parameter; the exponents are affine with a >= 0.
Claim proved when check() accepts: from the blank tape in state A the machine never halts.

Proof the checker carries out (all steps exact: no over-approximation anywhere).
  (1) BASE.  Simulating the machine from the blank tape for exactly T0 steps (no halt on the way) gives state q, head symbol h and
      exactly the tape S(n0).
  (2) STEP.  For every n >= n0 the machine, started in S(n), reaches S(n+1) (the same items with b replaced by a + b) after finitely
      many steps and without reading a halting transition.  The checker proves this ONCE, for symbolic n, by simulating the
      machine on the symbolic configuration with n0 as the smallest value of n.  Each simulated step is a real machine step on
      real cells, except for the chain rule below.
  Induction: S(n0) is reached; S(n) reached implies S(n+1) reached.  So the machine runs forever.
  Chain rule.  The head is about to enter a repeated block w^m (m >= 0 copies) in state q.  For a group size g (1..GROUP_MAX) with g
  dividing the growth rate a of the exponent (so that m mod g = b mod g for every n), the block is read as w^(g*m') followed by
  m mod g copies; when b mod g = 0 the rule is applied to groups of g copies, otherwise one copy is peeled first (below).
  The rule for g = 1: run the machine on ONE copy of w alone
  with the head entering its first cell in state q (copies are entered from the side nearest the head).  If the head leaves
  through the FAR end in the same state q (never leaving by the near end, never halting, never cycling inside the copy), then,
  because the run inside a copy reads only the cells of that copy, the same happens for each of the m copies in turn: the whole
  block is crossed, leaving behind m copies of the changed word w', head in state q at the first cell after the block.  If the
  chain rule does not apply, one copy is peeled off as m-1 copies plus w written out cell by cell, and simulation continues cell
  by cell (needs m >= 1, which the checker verifies for all n >= n0 because exponents are non-decreasing in n).
  Normal form (applied after every step, so that two descriptions of the same tape compare equal): exponents with a = 0 are written
  out, a block is replaced by its primitive root, adjacent blocks of the same word are merged, whole copies of w standing next to
  a block of w are absorbed into it, and trailing blank cells / blank blocks are dropped.  Each rule is an identity on tapes for
  all n >= n0, so equal normal forms mean equal tapes.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import tm
VERSION = 'bouncer_check-2'
GROUP_MAX = 6


class Fail(Exception):
    pass


def _mirror(s):
    return s.translate(str.maketrans('LR', 'RL'))


def _root(w):
    n = len(w)
    for p in range(1, n):
        if n % p == 0 and w == w[:p] * (n // p):
            return w[:p]
    return w


def _rule(H, n0):
    """First applicable normalisation rule applied to the list H; None if H is in normal form."""
    for x in H:
        if not isinstance(x, int):
            w, a, b = x
            if a < 0 or a * n0 + b < 0:
                raise Fail('a block exponent can be negative for n >= n0')
    if H:
        x = H[-1]
        if (isinstance(x, int) and x == 0) or (not isinstance(x, int) and not any(x[0])):
            return H[:-1]
    for i, x in enumerate(H):
        if not isinstance(x, int):
            w, a, b = x
            if a == 0:
                return H[:i] + list(w) * b + H[i + 1:]
            r = _root(w)
            if r != w:
                k = len(w) // len(r)
                return H[:i] + [(r, a * k, b * k)] + H[i + 1:]
    for i in range(len(H) - 1):
        x, y = H[i], H[i + 1]
        if not isinstance(x, int) and not isinstance(y, int) and x[0] == y[0]:
            return H[:i] + [(x[0], x[1] + y[1], x[2] + y[2])] + H[i + 2:]
    for i, x in enumerate(H):
        if isinstance(x, int):
            continue
        w, a, b = x; l = len(w)
        nxt = H[i + 1:i + 1 + l]
        if len(nxt) == l and all(isinstance(c, int) for c in nxt) and tuple(nxt) == w:
            return H[:i] + [(w, a, b + 1)] + H[i + 1 + l:]
        if i >= l:
            prv = H[i - l:i]
            if all(isinstance(c, int) for c in prv) and tuple(prv) == w:
                return H[:i - l] + [(w, a, b + 1)] + H[i + 1:]
    return None


def _norm(H, n0):
    H = list(H)
    while True:
        N = _rule(H, n0)
        if N is None:
            return tuple(H)
        H = N


def _traverse(T, word, q, d):
    """Run the machine on one copy of `word` (cells in the order the head meets them, direction d = +1 / -1 in the real tape).
    Returns ('far'|'near', cells, state) at the first moment the head leaves the copy, ('halt',) or ('loop',)."""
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


def _step(T, cfg, n0):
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
        wd, a, b = x
        if _traverse(T, wd, q2, d)[0] == 'halt':
            raise Fail('a halting transition is reached inside a repeated block')
        crossed = None; applicable = False
        for g in range(1, GROUP_MAX + 1):                      # chain rule on groups of g copies (needs g | a: then m mod g = b mod g for every n)
            if a % g:
                continue
            res = _traverse(T, wd * g, q2, d)
            if res[0] == 'far' and res[2] == q2:
                applicable = True
                if b % g == 0:
                    crossed = (tuple(reversed(res[1])), a // g, b // g)
                    break
        if crossed is not None:                                  # the whole block is crossed
            behind = [crossed] + behind
            ahead = ahead[1:]
            continue
        if a * n0 + b < 1:
            raise Fail('cannot peel a copy: the block may be empty')
        ahead = list(wd[1:]) + [(wd, a, b - 1)] + ahead[1:]
        hn = wd[0]
        break
    else:
        raise Fail('too many consecutive blocks')
    nL, nR = (behind, ahead) if d == 1 else (ahead, behind)
    return (q2, hn, _norm(nL, n0), _norm(nR, n0))


def _parse_half(items):
    out = []
    for x in items:
        if isinstance(x, int):
            if not 0 <= x <= 5:
                raise Fail('bad cell')
            out.append(x)
        else:
            w = tuple(int(c) for c in x['w']); a = int(x['a']); b = int(x['b'])
            if not w or any(not 0 <= c <= 5 for c in w) or a < 0:
                raise Fail('bad block')
            out.append((w, a, b))
    return out


def _shift(H):
    return [x if isinstance(x, int) else (x[0], x[1], x[2] + x[1]) for x in H]


def _expand(H, n):
    out = []
    for x in H:
        if isinstance(x, int):
            out.append(x)
        else:
            out.extend(x[0] * (x[1] * n + x[2]))
    return out


def check(string, cert, max_T0=5_000_000, max_derivation=20_000):
    """Return (ok, message, stats)."""
    try:
        if cert.get('kind') != 'bouncer':
            return False, 'unknown certificate kind', {}
        s = tm.validate(string)
        if cert.get('mirror'):
            s = _mirror(s)
        T = tm.parse(s)
        n0 = int(cert['n0']); T0 = int(cert['T0']); q = int(cert['q']); h = int(cert['h'])
        if n0 < 0 or not 0 <= T0 <= max_T0 or q not in (0, 1) or not 0 <= h <= 5:
            return False, 'bad parameters', {}
        L = _parse_half(cert['L']); R = _parse_half(cert['R'])
        # (1) base case: the real machine from the blank tape
        tape = {}; pos = 0; st = 0
        for _ in range(T0):
            a = tape.get(pos, 0)
            r = T[(st, a)]
            if r is None:
                return False, 'the machine halts before step T0', {}
            tape[pos] = r[0]; pos += r[1]; st = r[2]
        if st != q or tape.get(pos, 0) != h:
            return False, 'at step T0 the state or head symbol differs from the certificate', {}
        lo = min([pos] + list(tape)); hi = max([pos] + list(tape))
        left = [tape.get(pos - 1 - i, 0) for i in range(pos - lo)]
        right = [tape.get(pos + 1 + i, 0) for i in range(hi - pos)]
        lex = _expand(L, n0); rex = _expand(R, n0)
        strip = lambda v: v[:max((i + 1 for i, c in enumerate(v) if c), default=0)]
        if strip(left) != strip(lex) or strip(right) != strip(rex):
            return False, 'at step T0 the tape differs from S(n0)', {}
        # (2) step: S(n) reaches S(n+1) for every n >= n0
        start = (q, h, _norm(L, n0), _norm(R, n0))
        target = (q, h, _norm(_shift(L), n0), _norm(_shift(R), n0))
        cfg = start
        for i in range(max_derivation):
            cfg = _step(T, cfg, n0)
            if cfg == target:
                return True, 'induction proved: S(%d) is reached at step %d; S(n) reaches S(n+1) in %d symbolic steps; mirror=%s' % (n0, T0, i + 1, bool(cert.get('mirror'))), {'T0': T0, 'derivation_steps': i + 1}
        return False, 'S(n+1) not reached within %d symbolic steps' % max_derivation, {}
    except Fail as e:
        return False, 'derivation failed: %s' % (e,), {}
    except (KeyError, ValueError, TypeError, IndexError) as e:
        return False, 'malformed certificate: %s' % (e,), {}
