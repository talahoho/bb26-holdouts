"""Independent checker for RepWL certificates in the literature form (kind 'repwl3').  Shares no code with repwl3.py.

RepWL (Repeated Word List) was introduced by mxdys (Coq-BB5) and reproduced by savask and the bbchallenge community
(bbchallenge/bbchallenge-deciders, decider-repeated-word-list-reproduction, 2 symbols).  This is the k-symbol, any-state-count form.

Certificate: {'kind': 'repwl3', 'b': block size, 'T': exponent threshold >= 2, 'blocks': [block 0 = all blank, ...] (each a list of b cells),
              'configs': [[qs, a, L, R], ...]}
  qs = 2*q + e: machine state q and e = 0 when the head entered the current block through its left edge, 1 through its right edge.
  a  = id of the block under the head; L, R = the half tapes, lists of items [s, k, p] read OUTWARD from the head, each followed by infinitely many
  blank blocks.  An item [s, k, p] means the block s repeated k times (p = 0) or k or more times (p = 1, "s^k s*").

Claim proved when check() accepts: from the blank tape in state A the machine never reads a halting transition.

Argument.  gamma(c) = the set of real tapes (with head position and state) matched by a config c.
 * Macro step: the tape is cut into blocks of b cells with the head starting at the left edge of block 0.  One macro step runs the real machine inside
   the block under the head until it leaves the block.  If a halting transition is read inside, the config is rejected.  If the machine can never leave
   (a full inner state (q, position, cells) repeats) there is no successor and the real machine runs forever without halting.  Otherwise the block is
   replaced by the written block, the head leaves to the side d and the macro state becomes 2*q' + (0 if d = right else 1).
 * Successor enumeration: the written block is pushed on the half the head leaves, as the item [w, 1, 0]; the new head block is taken from the other
   half: empty half -> the blank block; item [s, k, 0] -> s, leaving [s, k-1, 0] (nothing if k = 1); item [s, k, 1] -> two cases that cover s^k s*:
   exactly k copies (head s, rest s^(k-1) exactly) or at least k+1 copies (head s, rest [s, k, 1]).
 * Normal form (every rule maps a half to a half matching a SUPERSET of the tapes, or the same set): (1) adjacent items with the same block merge,
   [s, k1, p1] [s, k2, p2] -> [s, k1+k2, p1 or p2]; (2) an item with k >= T becomes [s, T, 1]; (3) trailing items of the blank block are dropped
   (the background is blank anyway).  Every listed config must be in normal form.
By induction, every real configuration reachable from the start lies in gamma of a listed config; the checker verifies (a) the start config is listed,
(b) no listed config reads a halting transition, (c) every successor of every listed config is listed.  Block simulation inside the checker has a step cap
(5,000,000 steps per block); exceeding it rejects.
"""
VERSION = 'repwl3_check-1'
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
                T[(q, a)] = None
                continue
            if not (c[0].isdigit() and int(c[0]) < k and c[1] in 'LR' and 'A' <= c[2] < chr(ord('A') + n)):
                raise ValueError('malformed transition %r' % c)
            T[(q, a)] = (int(c[0]), 1 if c[1] == 'R' else -1, ord(c[2]) - 65)
    return n, k, T


def run_block(T, b, qs, cells):
    """Run the machine inside one block.  Returns ('halt',), ('loop',), ('timeout',) or ('exit', cells, d, qs')."""
    q, e = qs >> 1, qs & 1
    cells = list(cells)
    pos = 0 if e == 0 else b - 1
    saved = (q, pos, tuple(cells)); lim = 1
    for step in range(1, STEP_CAP + 1):
        r = T[(q, cells[pos])]
        if r is None:
            return ('halt',)
        w, d, q = r
        cells[pos] = w
        pos += d
        if pos < 0 or pos >= b:
            return ('exit', tuple(cells), d, 2 * q + (0 if d == 1 else 1))
        if q == saved[0] and pos == saved[1] and tuple(cells) == saved[2]:
            return ('loop',)
        if step == lim:                      # Brent: refresh the snapshot at powers of two
            saved = (q, pos, tuple(cells)); lim *= 2
    return ('timeout',)


def normal(H, Tk):
    """Normal form of a half (tuple of (s, k, p))."""
    out = []
    for (s, k, p) in H:
        if out and out[-1][0] == s:
            s0, k0, p0 = out[-1]
            out[-1] = (s, k0 + k, p0 | p)
        else:
            out.append((s, k, p))
    out = [(s, Tk, 1) if k >= Tk else (s, k, p) for (s, k, p) in out]
    while out and out[-1][0] == 0:
        out.pop()
    return tuple(out)


def take(H):
    """Head block and rest for every case of a half."""
    if not H:
        return [(0, ())]
    s, k, p = H[0]
    rest = H[1:]
    exact = (s, ((s, k - 1, 0),) + rest if k > 1 else rest)
    if p == 0:
        return [exact]
    return [exact, (s, ((s, k, 1),) + rest)]


def _items(H, N, Tk):
    out = []
    for it in H:
        if not (isinstance(it, (list, tuple)) and len(it) == 3):
            raise ValueError('malformed item %r' % (it,))
        s, k, p = it
        if not (isinstance(s, int) and isinstance(k, int) and isinstance(p, int) and 0 <= s < N and 1 <= k <= Tk and p in (0, 1)):
            raise ValueError('malformed item %r' % (it,))
        out.append((s, k, p))
    return tuple(out)


def check(string, cert, max_configs=2_000_000):
    """Return (ok, message, stats)."""
    try:
        if not isinstance(cert, dict) or cert.get('kind') != 'repwl3':
            return False, 'unknown certificate kind', {}
        nq, nk, T = parse_machine(string)
        b = cert['b']; Tk = cert['T']
        if not (isinstance(b, int) and isinstance(Tk, int) and 1 <= b <= 4096 and 2 <= Tk <= 1000):
            return False, 'need integer block size 1..4096 and threshold T >= 2', {}
        blocks = [tuple(x) for x in cert['blocks']]
        if not blocks or blocks[0] != (0,) * b or len(set(blocks)) != len(blocks):
            return False, 'block table must start with the blank block and have no duplicates', {}
        if any(len(x) != b or any(not isinstance(c, int) or not 0 <= c < nk for c in x) for x in blocks):
            return False, 'malformed block in the table', {}
        N = len(blocks)
        bidx = {x: i for i, x in enumerate(blocks)}
        cfgs = set()
        for qs, a, L, R in cert['configs']:
            if not (isinstance(qs, int) and isinstance(a, int) and 0 <= qs < 2 * nq and 0 <= a < N):
                return False, 'malformed macro state or head block', {}
            L = _items(L, N, Tk); R = _items(R, N, Tk)
            if normal(L, Tk) != L or normal(R, Tk) != R:
                return False, 'a listed config is not in normal form', {}
            cfgs.add((qs, a, L, R))
        if len(cfgs) > max_configs:
            return False, 'too many configs', {}
        if (0, 0, (), ()) not in cfgs:
            return False, 'the start config is not listed', {}
        cache = {}
        n_succ = 0
        for (qs, a, L, R) in sorted(cfgs):
            key = (qs, a)
            if key not in cache:
                cache[key] = run_block(T, b, qs, blocks[a])
            r = cache[key]
            if r[0] == 'halt':
                return False, 'a listed config reaches a halting transition (macro state %d, block %d)' % (qs, a), {}
            if r[0] == 'timeout':
                return False, 'block simulation exceeded the step cap (macro state %d, block %d)' % (qs, a), {}
            if r[0] == 'loop':
                continue
            _, nb, d, qs2 = r
            if nb not in bidx:
                return False, 'block table not closed: %s' % (nb,), {}
            w = bidx[nb]
            if d == 1:
                pushed = normal(((w, 1, 0),) + L, Tk)
                nxt = [(qs2, c, pushed, normal(rest, Tk)) for c, rest in take(R)]
            else:
                pushed = normal(((w, 1, 0),) + R, Tk)
                nxt = [(qs2, c, normal(rest, Tk), pushed) for c, rest in take(L)]
            for c in nxt:
                n_succ += 1
                if c not in cfgs:
                    return False, 'a successor is not listed: macro state %d head %d left %s right %s' % c, {}
        return True, 'closed: %d configs, b=%d, T=%d, %d blocks, %d successor checks, no halting config' % (len(cfgs), b, Tk, N, n_succ), \
            {'configs': len(cfgs), 'blocks': N, 'b': b, 'T': Tk}
    except (KeyError, ValueError, TypeError, IndexError) as e:
        return False, 'malformed certificate: %s' % (e,), {}
