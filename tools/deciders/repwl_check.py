"""Independent checker for Repeated Word List certificates (kind 'repwl').  Shares no code with repwl.py.

Certificate: b (block size), blocks (the symbol table: id -> tuple of b cells, id 0 = all blank), Lmax, m (normalisation
parameters) and `configs`, a list of [q, a, L, R] over MACRO states q = 2*state + e and macro symbols a = block ids
(see macro_ref.py); L and R are lists of items read outward from the head, an item is an int (one block) or a list w
(one or more copies of the word w).  Every half is followed by infinitely many blank blocks.  b = 1 is the plain machine.

Claim proved when check() accepts: from the blank tape in state A the machine never reads a halting transition.

Argument.  gamma(c) = the set of real configurations matched by c.  (1) The start (A, blank head, blank halves) is
the config [0, 0, [], []]; it must be listed.  (2) No listed config has a halting macro transition (the real machine
reading a halting transition inside the block; a block in which the machine cycles forever has no successor).  (3) For every
listed config the checker enumerates every successor config (the head takes its symbol from the neighbouring half; a
repeated word w+ gives two cases: exactly one copy, or at least two) and applies the normalisation below; the
normalised result must be a listed config.  Every normalisation rule replaces a half by one matching a superset of the
tapes, and the enumerated successors cover every real step from gamma(c).  So by induction every reachable real
configuration lies in gamma of a listed config, and none of those reads a halting cell.
Normalisation (parameters Lmax, m).  Apply the first applicable rule, in this order and at the leftmost position,
until none applies:
  1 drop the last item if it is the cell 0 or a repeated word of only 0s
  2 replace a repeated word by its primitive root (w = v^k, k >= 2  ->  v)
  3 two adjacent equal repeated words w+ w+  ->  w+
  4 |w| ints spelling w directly after or directly before w+  ->  deleted
  5 in a maximal run of ints, for the smallest l = 1..Lmax and then the leftmost position holding u^m (|u| = l),
    replace those m copies by u+
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import tm
import macro_ref
VERSION = 'repwl_check-2'


def _is_rep(x):
    return isinstance(x, tuple)


def _primitive(w):
    for p in range(1, len(w)):
        if len(w) % p == 0 and w[:p] * (len(w) // p) == w:
            return w[:p]
    return w


def _one_rule(H, Lmax, m):
    n = len(H)
    if n and (H[-1] == 0 and not _is_rep(H[-1]) or (_is_rep(H[-1]) and all(c == 0 for c in H[-1]))):
        return H[:-1]
    for i in range(n):
        if _is_rep(H[i]) and _primitive(H[i]) != H[i]:
            return H[:i] + (_primitive(H[i]),) + H[i + 1:]
    for i in range(n - 1):
        if _is_rep(H[i]) and H[i] == H[i + 1]:
            return H[:i + 1] + H[i + 2:]
    for i in range(n):
        if not _is_rep(H[i]):
            continue
        w = H[i]; l = len(w)
        after = H[i + 1:i + 1 + l]
        if len(after) == l and not any(_is_rep(x) for x in after) and tuple(after) == w:
            return H[:i + 1] + H[i + 1 + l:]
        if i >= l:
            before = H[i - l:i]
            if not any(_is_rep(x) for x in before) and tuple(before) == w:
                return H[:i - l] + H[i:]
    i = 0
    while i < n:
        if _is_rep(H[i]):
            i += 1
            continue
        j = i
        while j < n and not _is_rep(H[j]):
            j += 1
        run = H[i:j]
        for l in range(1, Lmax + 1):
            for p in range(len(run) - l * m + 1):
                u = run[p:p + l]
                if all(run[p + t * l:p + (t + 1) * l] == u for t in range(m)):
                    return H[:i + p] + (u,) + H[i + p + l * m:]
        i = j
    return None


def _normal(H, Lmax, m):
    while True:
        N = _one_rule(H, Lmax, m)
        if N is None:
            return H
        H = N


def _pop(H):
    if len(H) == 0:
        return [(0, H)]
    x = H[0]
    if not _is_rep(x):
        return [(x, H[1:])]
    return [(x[0], tuple(x[1:]) + H[1:]), (x[0], tuple(x[1:]) + (x,) + H[1:])]


def _tup(H):
    return tuple(tuple(x) if isinstance(x, list) else x for x in H)


def check(string, cert, max_configs=2_000_000):
    """Return (ok, message, stats)."""
    try:
        if cert.get('kind') != 'repwl':
            return False, 'unknown certificate kind', {}
        Lmax = int(cert['Lmax']); m = int(cert['m']); b = int(cert['b'])
        if Lmax < 1 or m < 2 or not 1 <= b <= 8:
            return False, 'need Lmax >= 1, m >= 2 and 1 <= b <= 8', {}
        T = tm.parse(string)
        blocks = [tuple(x) for x in cert['blocks']]
        if not macro_ref.valid_table(blocks, b):
            return False, 'bad block table', {}
        bidx = {x: i for i, x in enumerate(blocks)}
        N = len(blocks)
        cfgs = set()
        for q, a, L, R in cert['configs']:
            L = _tup(L); R = _tup(R)
            for H in (L, R):
                for x in H:
                    if _is_rep(x):
                        if len(x) == 0 or any(not isinstance(c, int) or not 0 <= c < N for c in x):
                            return False, 'malformed repeated word', {}
                    elif not isinstance(x, int) or not 0 <= x < N:
                        return False, 'malformed block', {}
            if q not in (0, 1, 2, 3) or not 0 <= a < N:
                return False, 'malformed macro state or head block', {}
            if _normal(L, Lmax, m) != L or _normal(R, Lmax, m) != R:
                return False, 'a listed config is not in normal form', {}
            cfgs.add((q, a, L, R))
        if len(cfgs) > max_configs:
            return False, 'too many configs', {}
        if (0, 0, (), ()) not in cfgs:
            return False, 'the start config is not listed', {}
        for (q, a, L, R) in cfgs:
            r = macro_ref.macro_step(T, b, q, blocks[a])
            if r[0] == 'halt':
                return False, 'a listed config reaches a halting transition (macro state %d, block %s)' % (q, blocks[a]), {}
            if r[0] == 'loop':
                continue
            _, nb, d, q2 = r
            if nb not in bidx:
                return False, 'block table not closed: %s' % (nb,), {}
            w = bidx[nb]
            if d == 1:
                nxt = [(q2, c, _normal((w,) + L, Lmax, m), _normal(R2, Lmax, m)) for c, R2 in _pop(R)]
            else:
                nxt = [(q2, c, _normal(L2, Lmax, m), _normal((w,) + R, Lmax, m)) for c, L2 in _pop(L)]
            for c in nxt:
                if c not in cfgs:
                    return False, 'a successor is not listed: macro state %d head %d left %s right %s' % (c[0], c[1], c[2], c[3]), {}
        return True, 'closed: %d configs, b=%d, Lmax=%d, m=%d, no halting config, every successor listed' % (len(cfgs), b, Lmax, m), {'configs': len(cfgs)}
    except (KeyError, ValueError, TypeError, IndexError) as e:
        return False, 'malformed certificate: %s' % (e,), {}
