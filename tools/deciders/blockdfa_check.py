"""Independent checker for block-DFA certificates (kind 'blockdfa').  Shares no code with blockdfa.py.

Certificate: {'kind': 'blockdfa', 'b': block size, 'blocks': [block 0 = all blank, ...] (each a list of b cells), 'states': number of automaton states (0 = start),
              'edgesL', 'edgesR': [[state, block, state], ...] (tabulated transitions of the left / right automaton), 'tuples': [[qs, a, x, r], ...]}
  qs = 2*q + e (machine state q, e = 0 if the head entered the block through its left edge, 1 through the right edge), a = head block id, x, r = automaton states.
  The generator that produced the automata (certificate field 'generator') is not used: any pair of partial deterministic transition tables is accepted.

Claim proved when check() accepts: from the blank tape in state A the machine never reads a halting transition.

Argument.  Cut the tape into blocks of b cells with the head entering block 0 at its left edge; every block on the tape is the blank block or the result of a block
step, so it is in the table.  A macro configuration is (qs, u, a, v): left blocks u (infinitely many blank blocks beyond), head block a, right blocks v (u_k and v_1 next
to the head).  The tables EL, ER are partial functions (state, block) -> state, with EL(0, blank) = 0 = ER(0, blank).  For a left half u_1 .. u_k the left state is
x(u) = EL(... EL(EL(0, u_1), u_2) ..., u_k) and for a right half v_1 .. v_m the right state is r(v) = ER(... ER(0, v_m) ..., v_1) (halves are read from the far end
towards the head; blank padding does not matter because of the loops at 0); we claim these are defined for every reachable configuration, and that
(qs, a, x(u), r(v)) is a listed tuple.  Start: (0, 0, 0, 0).  For a listed tuple the block step is rejected if it reads a halting transition; if the machine never
leaves the block (a full inner state repeats) there is no successor; otherwise it writes w, leaves to side d, new macro state qs2.
 * Right move (d = right): u' = u w, v = b v'.  The tuple needs EL(x, w) (it must be tabulated); x(u') = EL(x, w).  r(v') = r'' with ER(r'', b) = r(v) = r.  The head block b
   was put on the right half by an earlier left move (or belongs to the initial blank background: b = blank, r'' = 0), and that move, seen from the tuple covering the
   configuration at that time (whose right state is the real r(v')), tabulated the edge ER(r'', b) = r.  So the real pair (r'', b) is among the tabulated edges into r, and
   it suffices that for EVERY tabulated edge ER(r'', b) = r the tuple (qs2, b, EL(x, w), r'') is listed.
 * Left move: symmetric: ER(r, w) must be tabulated, and for every tabulated edge EL(x'', c) = x the tuple (qs2, c, x'', ER(r, w)) must be listed.
The edge argument is an induction on the run together with the invariant "the covering tuple of the current configuration is listed and every edge (x(u'), c) -> x(u' c) of
the current left half u' c and every edge (r(v'), b) -> r(b v') of the current right half b v' is tabulated"; it holds at the start (only the blank loops are needed) and the
closure conditions maintain it.  Extra tabulated edges only add obligations.  The checker verifies: the table (blank first, no duplicates), both edge tables (functions,
valid states, blank loops at 0), the start tuple, no halting block step, both closure conditions.  Block simulation has a step cap (5,000,000 steps per block).
"""
VERSION = 'blockdfa_check-1'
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
        if step == lim:
            saved = (q, pos, tuple(cells)); lim *= 2
    return ('timeout',)


def check(string, cert, max_tuples=3_000_000, max_cells=20_000_000):
    """Return (ok, message, stats)."""
    try:
        if not isinstance(cert, dict) or cert.get('kind') != 'blockdfa':
            return False, 'unknown certificate kind', {}
        nq, nk, T = parse_machine(string)
        b = cert['b']
        if not (isinstance(b, int) and 1 <= b <= 4096):
            return False, 'need integer block size 1..4096', {}
        blocks = [tuple(x) for x in cert['blocks']]
        if not blocks or blocks[0] != (0,) * b or len(set(blocks)) != len(blocks):
            return False, 'block table must start with the blank block and have no duplicates', {}
        if any(len(x) != b or any(not isinstance(c, int) or not 0 <= c < nk for c in x) for x in blocks):
            return False, 'malformed block in the table', {}
        N = len(blocks); bidx = {x: i for i, x in enumerate(blocks)}
        S = cert['states']
        if not (isinstance(S, int) and 1 <= S <= 50_000_000):
            return False, 'bad number of states', {}
        tabs = []
        for key in ('edgesL', 'edgesR'):
            E = {}
            for p, c, q in cert[key]:
                if not (isinstance(p, int) and isinstance(c, int) and isinstance(q, int) and 0 <= p < S and 0 <= q < S and 0 <= c < N):
                    return False, 'malformed edge in %s' % key, {}
                if E.setdefault((p, c), q) != q:
                    return False, '%s is not a function' % key, {}
            if E.get((0, 0)) != 0:
                return False, '%s: the blank loop at the start state is missing' % key, {}
            tabs.append(E)
        EL, ER = tabs
        preL = {}; preR = {}
        for (p, c), q in EL.items(): preL.setdefault(q, []).append((c, p))
        for (p, c), q in ER.items(): preR.setdefault(q, []).append((c, p))
        tuples = set()
        for qs, a, x, r in cert['tuples']:
            if not (isinstance(qs, int) and isinstance(a, int) and isinstance(x, int) and isinstance(r, int) and 0 <= qs < 2 * nq and 0 <= a < N and 0 <= x < S and 0 <= r < S):
                return False, 'malformed tuple', {}
            tuples.add((qs, a, x, r))
        if len(tuples) > max_tuples:
            return False, 'too many tuples', {}
        if (0, 0, 0, 0) not in tuples:
            return False, 'the start tuple is not listed', {}
        cache = {}; n_checks = 0
        for (qs, a, x, r) in sorted(tuples):
            key = (qs, a)
            if key not in cache:
                cache[key] = run_block(T, b, qs, blocks[a])
            res = cache[key]
            if res[0] == 'halt':
                return False, 'a listed tuple reaches a halting transition (macro state %d, block %d)' % (qs, a), {}
            if res[0] == 'timeout':
                return False, 'block simulation exceeded the step cap (macro state %d, block %d)' % (qs, a), {}
            if res[0] == 'loop':
                continue
            _, nb, d, qs2 = res
            if nb not in bidx:
                return False, 'block table not closed: %s' % (nb,), {}
            w = bidx[nb]
            if d == 1:
                if (x, w) not in EL:
                    return False, 'left edge (%d, %d) is not tabulated' % (x, w), {}
                x2 = EL[(x, w)]
                for (c, r2) in preR.get(r, ()):
                    n_checks += 1
                    if (qs2, c, x2, r2) not in tuples:
                        return False, 'right-move successor not listed: macro state %d head %d left %d right %d' % (qs2, c, x2, r2), {}
            else:
                if (r, w) not in ER:
                    return False, 'right edge (%d, %d) is not tabulated' % (r, w), {}
                r2 = ER[(r, w)]
                for (c, x2) in preL.get(x, ()):
                    n_checks += 1
                    if (qs2, c, x2, r2) not in tuples:
                        return False, 'left-move successor not listed: macro state %d head %d left %d right %d' % (qs2, c, x2, r2), {}
        return True, 'closed: %d tuples, %d automaton states, %d+%d edges, %d blocks, b=%d, %d closure checks, no halting tuple' % (len(tuples), S, len(EL), len(ER), N, b, n_checks), \
            {'tuples': len(tuples), 'states': S, 'blocks': N, 'b': b}
    except (KeyError, ValueError, TypeError, IndexError) as e:
        return False, 'malformed certificate: %s' % (e,), {}
