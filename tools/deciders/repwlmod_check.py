"""Independent checker for RepWL-with-modular-exponents certificates (kind 'repwlmod').  Shares no code with repwlmod.py.

Certificate: {'kind': 'repwlmod', 'b': block size, 'T': threshold >= 2, 'm': modulus >= 1, 'blocks': [block 0 = all blank, ...] (each a list of b cells),
              'configs': [[qs, a, L, R], ...]}
  qs = 2*q + e (machine state q, e = 0 if the head entered the block through its left edge, 1 through the right edge), a = head block id, L and R = half tapes
  read OUTWARD from the head, lists of items [s, k, p], each half followed by infinitely many blank blocks.  Item meaning: p = 0: exactly k copies of block s
  (1 <= k <= T-1); p = 1: c copies with c >= T and c = k (mod m) (0 <= k < m).

Claim proved when check() accepts: from the blank tape in state A the machine never reads a halting transition.

Argument.  gamma(c) = the set of real tapes (head position, state) matched by a config.  Macro step: the tape is cut into blocks of b cells with the head entering
block 0 at its left edge; one macro step runs the real machine inside the head block until it leaves (halting transition read => reject; never leaves, i.e. an inner
state repeats => no successor, the real machine runs forever without halting).  The written block is pushed on the half the head leaves; the new head block is taken
from the other half.  Rules, each mapping a set of tapes into the same or a larger one:
 * push w: the item [w, 1, 0] in front; adjacent items of one block merge: counts add (exact+exact = n copies: exact if n < T, otherwise the modular item with residue
   n mod m, a superset of {n}; exact+modular and modular+modular: the residues add and the bound c >= T stays true since the sum of counts is >= T); trailing items of the
   blank block are dropped (the background is blank anyway).
 * take from an empty half: the blank block, rest empty.  From [s, k, 0]: head s, rest [s, k-1, 0] (nothing if k = 1).  From [s, r, 1] (c >= T, c = r mod m): c = T is
   possible only if T = r (mod m): head s, rest exactly T-1 copies; c >= T+1 (always possible): head s, rest = c-1 >= T copies with residue r-1 mod m.
Every listed config must be in normal form (no adjacent items of one block, no trailing blank item, items well formed).  By induction every real configuration reachable
from the start lies in gamma of a listed config, because the checker verifies: (a) the start config is listed, (b) no listed config reads a halting transition, (c) every
successor of every listed config is listed.  Block simulation has a step cap (5,000,000 steps per block); exceeding it rejects.
"""
VERSION = 'repwlmod_check-1'
STEP_CAP = 5_000_000


def parse_machine(s):
    rows = s.strip().split('_')
    if not rows or not rows[0] or any(len(r) != len(rows[0]) or len(r) % 3 for r in rows):
        raise ValueError('malformed machine string')
    n, k = len(rows), len(rows[0]) // 3
    T = {}
    for q, r in enumerate(rows):
        for a in range(k):
            c = r[3 * a:3 * a + 3]
            if c == '---':
                T[(q, a)] = None; continue
            if not (c[0].isdigit() and int(c[0]) < k and c[1] in 'LR' and 'A' <= c[2] < chr(ord('A') + n)):
                raise ValueError('malformed transition %r' % c)
            T[(q, a)] = (int(c[0]), 1 if c[1] == 'R' else -1, ord(c[2]) - 65)
    return n, k, T


def run_block(T, b, qs, cells):
    q, e = qs >> 1, qs & 1
    cells = list(cells); pos = 0 if e == 0 else b - 1
    saved = (q, pos, tuple(cells)); lim = 1
    for step in range(1, STEP_CAP + 1):
        r = T[(q, cells[pos])]
        if r is None: return ('halt',)
        w, d, q = r
        cells[pos] = w; pos += d
        if pos < 0 or pos >= b: return ('exit', tuple(cells), d, 2 * q + (0 if d == 1 else 1))
        if q == saved[0] and pos == saved[1] and tuple(cells) == saved[2]: return ('loop',)
        if step == lim: saved = (q, pos, tuple(cells)); lim *= 2
    return ('timeout',)


def _join(u, v, Tk, m):
    """Merge two items of one block, u nearer the head."""
    s, x, p = u; _, y, q = v
    if p == 0 and q == 0:
        n = x + y
        return (s, n, 0) if n < Tk else (s, n % m, 1)
    return (s, (x + y) % m, 1)


def normal(H, Tk, m):
    out = []
    for it in H:
        out.append(_join(out.pop(), it, Tk, m) if out and out[-1][0] == it[0] else it)
    while out and out[-1][0] == 0:
        out.pop()
    return tuple(out)


def take(H, Tk, m):
    if not H: return [(0, ())]
    s, k, p = H[0]; rest = H[1:]
    if p == 0: return [(s, (((s, k - 1, 0),) + rest) if k > 1 else rest)]
    cases = []
    if k == Tk % m: cases.append((s, ((s, Tk - 1, 0),) + rest))
    cases.append((s, ((s, (k - 1) % m, 1),) + rest))
    return cases


def _items(H, N, Tk, m):
    out = []
    for it in H:
        if not (isinstance(it, (list, tuple)) and len(it) == 3): raise ValueError('malformed item %r' % (it,))
        s, k, p = it
        if not (isinstance(s, int) and isinstance(k, int) and isinstance(p, int) and 0 <= s < N and p in (0, 1)): raise ValueError('malformed item %r' % (it,))
        if p == 0 and not 1 <= k <= Tk - 1: raise ValueError('exact item out of range %r' % (it,))
        if p == 1 and not 0 <= k < m: raise ValueError('modular item out of range %r' % (it,))
        out.append((s, k, p))
    return tuple(out)


def check(string, cert, max_configs=2_000_000):
    """Return (ok, message, stats)."""
    try:
        if not isinstance(cert, dict) or cert.get('kind') != 'repwlmod': return False, 'unknown certificate kind', {}
        nq, nk, T = parse_machine(string)
        b = cert['b']; Tk = cert['T']; m = cert['m']
        if not (isinstance(b, int) and isinstance(Tk, int) and isinstance(m, int) and 1 <= b <= 4096 and 2 <= Tk <= 1000 and 1 <= m <= 1000):
            return False, 'need block size 1..4096, threshold >= 2, modulus >= 1', {}
        blocks = [tuple(x) for x in cert['blocks']]
        if not blocks or blocks[0] != (0,) * b or len(set(blocks)) != len(blocks): return False, 'block table must start with the blank block and have no duplicates', {}
        if any(len(x) != b or any(not isinstance(c, int) or not 0 <= c < nk for c in x) for x in blocks): return False, 'malformed block in the table', {}
        N = len(blocks); bidx = {x: i for i, x in enumerate(blocks)}
        cfgs = set()
        for qs, a, L, R in cert['configs']:
            if not (isinstance(qs, int) and isinstance(a, int) and 0 <= qs < 2 * nq and 0 <= a < N): return False, 'malformed macro state or head block', {}
            L = _items(L, N, Tk, m); R = _items(R, N, Tk, m)
            if normal(L, Tk, m) != L or normal(R, Tk, m) != R: return False, 'a listed config is not in normal form', {}
            cfgs.add((qs, a, L, R))
        if len(cfgs) > max_configs: return False, 'too many configs', {}
        if (0, 0, (), ()) not in cfgs: return False, 'the start config is not listed', {}
        cache = {}; n_succ = 0
        for (qs, a, L, R) in sorted(cfgs):
            key = (qs, a)
            if key not in cache: cache[key] = run_block(T, b, qs, blocks[a])
            r = cache[key]
            if r[0] == 'halt': return False, 'a listed config reaches a halting transition (macro state %d, block %d)' % (qs, a), {}
            if r[0] == 'timeout': return False, 'block simulation exceeded the step cap (macro state %d, block %d)' % (qs, a), {}
            if r[0] == 'loop': continue
            _, nb, d, qs2 = r
            if nb not in bidx: return False, 'block table not closed: %s' % (nb,), {}
            w = bidx[nb]
            if d == 1:
                pushed = normal(((w, 1, 0),) + L, Tk, m)
                nxt = [(qs2, c, pushed, normal(rest, Tk, m)) for c, rest in take(R, Tk, m)]
            else:
                pushed = normal(((w, 1, 0),) + R, Tk, m)
                nxt = [(qs2, c, normal(rest, Tk, m), pushed) for c, rest in take(L, Tk, m)]
            for c in nxt:
                n_succ += 1
                if c not in cfgs: return False, 'a successor is not listed: macro state %d head %d left %s right %s' % c, {}
        return True, 'closed: %d configs, b=%d, T=%d, m=%d, %d blocks, %d successor checks, no halting config' % (len(cfgs), b, Tk, m, N, n_succ), \
            {'configs': len(cfgs), 'blocks': N, 'b': b, 'T': Tk, 'm': m}
    except (KeyError, ValueError, TypeError, IndexError) as e:
        return False, 'malformed certificate: %s' % (e,), {}
