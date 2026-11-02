"""Repeated Word List (RepWL) decider for k-symbol machines.  Our own variant, written for the 6-symbol alphabet.

Sound proof of NON-HALTING when it succeeds (the certificate is re-checked by repwl_check.py, which shares no code
with this file).  A failure proves nothing.

Block size b.  The machine is first turned into its block macro machine (macro.py): the tape is cut into blocks of b
cells, a macro step runs the real machine inside the block under the head until it leaves.  b = 1 is the plain machine.
Everything below talks about macro states q and macro symbols (blocks).
Abstract configurations.  (q, a, L, R): macro state q, head symbol a, and two half-tapes L (left) and R (right), each a tuple
of items read OUTWARD from the head and followed by infinitely many blanks.  An item is
    an int s          the single cell s
    a tuple w         one or more copies of the word w:  w w ... w  (at least one copy; w read outward)
A config stands for every real configuration whose halves are matched by these patterns.
Step.  Writing x and moving: the written cell is pushed onto the half the head leaves; the head symbol is taken from the
other half: an empty half gives a blank, an int gives itself, and a repeated word w+ gives w[0] with TWO successors
(exactly one copy of w was there: the rest is w[1:] ; or at least two copies: the rest is w[1:] followed by w+).
Normalisation (parameters Lmax, m; every rule maps a half to a half that matches a SUPERSET, so it is sound).  Repeat the
first applicable rule (in this order, leftmost position) until none applies:
    1  drop the last item if it is the cell 0 or a repeated word made only of 0s          (blank background)
    2  replace a repeated word w (a tuple) by its primitive root v if w = v^k, k >= 2
    3  two adjacent equal repeated words w+ w+  ->  w+
    4  literal cells equal to w directly after or directly before w+ (the run of |w| ints is spelled w)  ->  delete them
    5  fold: in a maximal run of ints, take the smallest l in 1..Lmax and then the leftmost position where the run holds
       u u ... u (m copies, |u| = l); replace those m copies by the single item u+
The search explores every successor of every reached normal-form config (breadth-first over a worklist).  If the set of
normal-form configs is closed and no config has a halting transition, the machine never halts.
Parameters: Lmax (longest repeated word), m (copies needed before a run is folded), max_configs, max_half.
"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import tm
from macro import Macro
VERSION = 'repwl-2'


def _root(w):
    n = len(w)
    for p in range(1, n):
        if n % p == 0 and w == w[:p] * (n // p):
            return w[:p]
    return w


def _norm_once(H, Lmax, m):
    """Apply the first applicable normalisation rule; return the new list or None."""
    if H:
        x = H[-1]
        if x == 0 or (isinstance(x, tuple) and not any(x)):
            return H[:-1]
    for i, x in enumerate(H):
        if isinstance(x, tuple):
            r = _root(x)
            if r != x:
                return H[:i] + [r] + H[i + 1:]
    for i in range(len(H) - 1):
        if isinstance(H[i], tuple) and H[i] == H[i + 1]:
            return H[:i + 1] + H[i + 2:]
    for i, x in enumerate(H):
        if isinstance(x, tuple):
            l = len(x)
            seg = H[i + 1:i + 1 + l]
            if len(seg) == l and all(isinstance(y, int) for y in seg) and tuple(seg) == x:
                return H[:i + 1] + H[i + 1 + l:]
            seg = H[i - l:i] if i - l >= 0 else None
            if seg is not None and len(seg) == l and all(isinstance(y, int) for y in seg) and tuple(seg) == x:
                return H[:i - l] + H[i:]
    i = 0
    while i < len(H):
        if not isinstance(H[i], int):
            i += 1; continue
        j = i
        while j < len(H) and isinstance(H[j], int):
            j += 1
        run = H[i:j]
        for l in range(1, Lmax + 1):
            for p in range(0, len(run) - l * m + 1):
                u = tuple(run[p:p + l])
                if tuple(run[p:p + l * m]) == u * m:
                    return H[:i + p] + [u] + H[i + p + l * m:]
        i = j
    return None


def normalize(H, Lmax, m):
    H = list(H)
    while True:
        N = _norm_once(H, Lmax, m)
        if N is None:
            return tuple(H)
        H = N


def _take(H):
    """Head symbol and remaining half; a repeated word branches in two."""
    if not H:
        return [(0, ())]
    x = H[0]
    if isinstance(x, int):
        return [(x, H[1:])]
    rest = tuple(x[1:])
    return [(x[0], rest + H[1:]), (x[0], rest + (x,) + H[1:])]


def successors(M, cfg, Lmax, m):
    """Normalised successors of a config; None if its macro transition halts; [] if the block loops forever."""
    q, a, L, R = cfg
    r = M.step(q, a)
    if r is None:
        return None
    if r == 'loop':
        return []
    w, d, q2 = r
    out = []
    if d == 1:
        L2 = (w,) + L
        for b, R2 in _take(R):
            out.append((q2, b, normalize(L2, Lmax, m), normalize(R2, Lmax, m)))
    else:
        R2 = (w,) + R
        for b, L2 in _take(L):
            out.append((q2, b, normalize(L2, Lmax, m), normalize(R2, Lmax, m)))
    return out


def decide(string, b=1, Lmax=3, m=3, max_configs=20_000, max_half=40, secs=30.0):
    """Return dict(result, configs, secs, cert).  result: PROVED_NONHALT | HALT_REACHABLE_IN_ABSTRACTION | LIMIT."""
    t0 = time.time()
    M = Macro(tm.parse(string), b)
    start = (0, 0, (), ())
    seen = {start}
    work = [start]
    ctr = 0

    def out(res):
        d = {'result': res, 'configs': len(seen), 'secs': round(time.time() - t0, 3), 'b': b, 'Lmax': Lmax, 'm': m}
        if res == 'PROVED_NONHALT':
            d['cert'] = {'kind': 'repwl', 'b': b, 'Lmax': Lmax, 'm': m, 'blocks': M.table(),
                         'configs': [[q, a, [list(x) if isinstance(x, tuple) else x for x in L], [list(x) if isinstance(x, tuple) else x for x in R]]
                                     for (q, a, L, R) in sorted(seen, key=repr)]}
        return d

    while work:
        cfg = work.pop()
        sc = successors(M, cfg, Lmax, m)
        if sc is None:
            return out('HALT_REACHABLE_IN_ABSTRACTION')
        for c in sc:
            if c not in seen:
                if len(c[2]) > max_half or len(c[3]) > max_half:
                    return out('LIMIT')
                seen.add(c); work.append(c)
        ctr += 1
        if len(seen) > max_configs or ((ctr & 255) == 0 and time.time() - t0 > secs):
            return out('LIMIT')
    return out('PROVED_NONHALT')


def main():
    import argparse, json
    ap = argparse.ArgumentParser()
    ap.add_argument('machine')
    ap.add_argument('--b', type=int, default=1); ap.add_argument('--Lmax', type=int, default=3); ap.add_argument('--m', type=int, default=3)
    ap.add_argument('--max-configs', type=int, default=20_000); ap.add_argument('--cert')
    a = ap.parse_args()
    s = a.machine
    if s.isdigit(): s = tm.from_list(int(s))
    r = decide(tm.validate(s), a.b, a.Lmax, a.m, a.max_configs)
    cert = r.pop('cert', None)
    print(r)
    if cert:
        import repwl_check
        ok, msg, _ = repwl_check.check(s, cert)
        print('independent check:', ok, msg)
        if a.cert: json.dump(cert, open(a.cert, 'w'))


if __name__ == '__main__':
    main()
