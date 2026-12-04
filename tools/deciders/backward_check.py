"""Independent checker for backward-reasoning certificates (kind 'backward').  Shares no code with backward.py.

Certificate: {'kind': 'backward', 'k': radius, 'patterns': [[state, left, head, right], ...]}
  left / right: lists of known cells next to the head (index 0 adjacent), null = unknown.  A pattern matches a configuration
  when the machine is in `state`, the head reads `head`, and every non-null cell agrees; all other cells are unconstrained.

Claim proved when check() accepts: from the blank tape in state A the machine never reads a halting transition.

Argument.  Let H be the set of listed patterns.  The checker verifies
  (1) for every halting transition (q, a) with a a symbol that can occur on a tape, the pattern "state q, head a, nothing else known" is in H;
  (2) H is closed under predecessors: for every pattern p in H and every non-halting transition (q', a') -> (w, D, q) into the state q of p,
      either the transition cannot have produced a configuration matched by p (the cell the head just left is known in p and differs from w),
      or the pattern of the configuration before the step is in H.  Written with the head at 0 and cells at integer offsets: after the
      step the head is at 0 and the cell it left is at -D; before the step the head was at -D, so every offset o of p is o + D
      before the step, the cell at offset 0 of p (the symbol under the head after the step) becomes offset D, the head cell before the step
      holds a', and cells beyond the radius k are forgotten (forgetting only makes a pattern more general);
  (3) no pattern of H matches the start configuration (state A, head on a blank, every known cell 0).
A symbol can occur on a tape only if it is 0 or is written by some transition; transitions reading other symbols are never executed.
Soundness: suppose the run from the start reads a halting transition at step t.  The configuration at step t is matched by a pattern of (1).
Going back one step, the configuration at step t-1 executed a transition into the state of the pattern, wrote the cell the head left, and
by (2) is matched by a pattern of H; by induction the start configuration is matched by a pattern of H, contradicting (3).
"""
VERSION = 'backward_check-1'


def _parse(s):
    rows = s.strip().split('_')
    if not rows or any(len(r) != len(rows[0]) or len(r) % 3 for r in rows):
        raise ValueError('malformed machine string')
    T = {}
    for q, r in enumerate(rows):
        for a in range(len(r) // 3):
            c = r[3 * a:3 * a + 3]
            T[(q, a)] = None if c == '---' else (int(c[0]), 1 if c[1] == 'R' else -1, 'ABCDEFGH'.index(c[2]))
    return len(rows), len(rows[0]) // 3, T


def _norm(p, nq, ns):
    """Listed pattern -> (state, head symbol, frozenset of (offset, symbol))."""
    s, left, head, right = p
    s, head = int(s), int(head)
    if not (0 <= s < nq and 0 <= head < ns):
        raise ValueError('state or symbol out of range')
    cells = {}
    for i, x in enumerate(left):
        if x is not None:
            cells[-(i + 1)] = int(x)
    for i, x in enumerate(right):
        if x is not None:
            cells[i + 1] = int(x)
    if any(not 0 <= v < ns for v in cells.values()):
        raise ValueError('symbol out of range')
    return (s, head, frozenset(cells.items()))


def check(string, cert, max_patterns=3_000_000, require_start_excluded=True):
    """Return (ok, message, stats).  require_start_excluded=False checks only (1) and (2): used by the tests to compare closures; such a result is NOT a proof."""
    try:
        if cert.get('kind') != 'backward':
            return False, 'unknown certificate kind', {}
        k = int(cert['k'])
        if k < 1:
            return False, 'radius must be >= 1', {}
        nq, ns, T = _parse(string)
        if len(cert['patterns']) > max_patterns:
            return False, 'too many patterns', {}
        H = {_norm(p, nq, ns) for p in cert['patterns']}
        if any(abs(o) > k for (_, _, cells) in H for (o, _) in cells):
            return False, 'a pattern has a known cell beyond the radius', {}
        W = {0} | {v[0] for v in T.values() if v is not None}
        # (1) halting cells
        for (q, a), v in T.items():
            if v is None and a in W and (q, a, frozenset()) not in H:
                return False, 'halting pattern (state %d, symbol %d) is missing' % (q, a), {}
        # (3) the start configuration
        for (q, a, cells) in (H if require_start_excluded else ()):
            if q == 0 and a == 0 and all(x == 0 for (_, x) in cells):
                return False, 'a pattern matches the start configuration: %s' % ((q, a, sorted(cells)),), {'patterns': len(H)}
        # (2) closure under predecessors
        into = {}
        for (q1, a1), v in T.items():
            if v is not None and a1 in W:
                into.setdefault(v[2], []).append((q1, a1, v[0], v[1]))
        for (q, a, cells) in H:
            cd = dict(cells)
            for (q1, a1, w, D) in into.get(q, ()):
                if cd.get(-D, w) != w:                      # the cell the head left is known and differs from w
                    continue
                pre = {o + D: x for o, x in cd.items() if o != -D}
                pre[D] = a
                pre = frozenset((o, x) for o, x in pre.items() if abs(o) <= k and o != 0)
                if (q1, a1, pre) not in H:
                    return False, 'predecessor of %s through transition (%d,%d) is not listed' % ((q, a, sorted(cells)), q1, a1), {'patterns': len(H)}
        return True, 'closed: %d patterns (radius %d), every halting pattern covered, start not matched' % (len(H), k), {'patterns': len(H)}
    except (KeyError, ValueError, TypeError, IndexError) as e:
        return False, 'malformed certificate: %s' % (e,), {}
