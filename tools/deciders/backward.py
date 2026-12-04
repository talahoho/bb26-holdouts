"""D4: backward reasoning from the halting cells (search side).  Certificate checked by backward_check.py (shares no code).

A pattern is (s, L, c, R): machine state s, head symbol c, and the known cells to the left (L[0] is next to the head) and to
the right (R[0] next to the head) of the head.  A cell is a symbol or None (unknown); trailing unknowns are trimmed, and each side is cut
to at most k known-or-unknown cells (the radius).  A pattern stands for every configuration that agrees with it on its known cells.

The set H starts with one pattern per halting transition (state s, symbol c, nothing else known) and is closed under predecessor:
for each pattern and each transition (s', r') -> (w, D, s) into its state that is consistent with the pattern, the pattern of the
configuration before that step is added.  If the closure does not contain a pattern that matches the start configuration (state A,
blank tape), no real run reaches a halting transition: a run that halts has a last configuration matched by a halting pattern, and
every earlier configuration of the run is matched by a pattern of H, the first one being the start.

Cutting the radius forgets cells (the pattern gets more general), so the closure is finite and sound for every k; a larger k is more
precise.  Cells can only hold symbols in W = {0} + the symbols written by transitions, so patterns with other symbols are dropped.
"""
import time

VERSION = 'backward-1'


def parse_machine(s):
    rows = s.strip().split('_')
    n, k = len(rows), len(rows[0]) // 3
    T = {}
    for q, r in enumerate(rows):
        for a in range(k):
            c = r[3 * a:3 * a + 3]
            T[(q, a)] = None if c == '---' else (int(c[0]), 1 if c[1] == 'R' else -1, 'ABCDEFGH'.index(c[2]))
    return n, k, T


def trim(t, k):
    t = tuple(t[:k])
    while t and t[-1] is None:
        t = t[:-1]
    return t


def decide(string, k=4, max_patterns=2_000_000, secs=60.0, stop_at_start=True, _keep=None):
    """dict(result, ...): PROVED_NONHALT | HALT_REACHABLE_IN_ABSTRACTION (the start is matched) | LIMIT.
    stop_at_start=False completes the closure even when the start is matched (used by the tests, which compare the closure with the checker's);
    _keep, if a list, receives the closure set H."""
    t0 = time.time()
    nq, ns, T = parse_machine(string)
    W = {0} | {v[0] for v in T.values() if v}
    into = {}                                    # next state -> [(s', r', w, D)]
    for (q, a), v in T.items():
        if v is not None and a in W:
            into.setdefault(v[2], []).append((q, a, v[0], v[1]))
    H = set(); work = []
    halting = [(q, a) for (q, a), v in sorted(T.items()) if v is None and a in W]
    for (q, a) in halting:
        p = (q, (), a, ())
        H.add(p); work.append(p)

    def out(res, **kw):
        if _keep is not None:
            _keep.append(H)
        d = {'result': res, 'patterns': len(H), 'halting_cells': len(halting), 'k': k, 'secs': round(time.time() - t0, 3)}
        d.update(kw)
        if res == 'PROVED_NONHALT':
            d['cert'] = {'kind': 'backward', 'k': k, 'patterns': [[s, list(L), c, list(R)] for (s, L, c, R) in sorted(H, key=repr)]}
        return d

    def start_match(p):
        s, L, c, R = p
        return s == 0 and c == 0 and all(x in (None, 0) for x in L) and all(x in (None, 0) for x in R)

    if stop_at_start and any(start_match(p) for p in H):
        return out('HALT_REACHABLE_IN_ABSTRACTION', reason='start is itself a halting pattern')
    n = 0
    while work:
        n += 1
        if len(H) > max_patterns:
            return out('LIMIT', limit='max_patterns')
        if n % 2048 == 0 and time.time() - t0 > secs:
            return out('LIMIT', limit='secs')
        s, L, c, R = work.pop()
        for (s2, r2, w, D) in into.get(s, ()):
            if D == 1:                           # the head moved right: it was one cell to the left, and wrote w there
                if L and L[0] is not None and L[0] != w:
                    continue
                q = (s2, trim(L[1:], k), r2, trim((c,) + R, k))
            else:
                if R and R[0] is not None and R[0] != w:
                    continue
                q = (s2, trim((c,) + L, k), r2, trim(R[1:], k))
            if q in H:
                continue
            H.add(q); work.append(q)
            if stop_at_start and start_match(q):
                return out('HALT_REACHABLE_IN_ABSTRACTION', reason='the start configuration is matched')
    if any(start_match(p) for p in H):
        return out('HALT_REACHABLE_IN_ABSTRACTION', reason='the start configuration is matched')
    return out('PROVED_NONHALT')


if __name__ == '__main__':
    import sys, os, json
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    import tm
    mid = int(sys.argv[1]); kk = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    d = decide(tm.from_list(mid), k=kk); d.pop('cert', None); print(json.dumps(d))
