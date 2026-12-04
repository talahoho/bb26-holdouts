"""RepWL in the literature form (mxdys / savask / bbchallenge), for k-symbol machines with any number of states.  Certificate kind 'repwl3',
re-checked by repwl3_check.py (shares no code with this file).  A failure proves nothing.

Relation to repwl.py (our earlier variant, kind 'repwl'): that one folds arbitrary words w into w+ ("one or more copies") and forgets counts.  This one is
the published method: a half tape is a list of items  B^k  or  B^k+ (= B^k B*)  where B is ONE block of b cells, k is a count below the exponent
threshold T and k >= T collapses to B^T+.  Counting up to T is what keeps the abstraction precise enough to exclude the halting cells; periodic words
of period p are handled by choosing a block size that is a multiple of p, so the "per-block-size grid" (b, T) is the tuning space.

Search (as in the literature).  Config = (macro state, head block, left half, right half).  A macro step runs the machine inside the head block until
it leaves; the written block is pushed on the half the head leaves (equal neighbours merge, counts >= T generalise to T+); the next head block is
taken from the other half; facing B^k+ the search branches in two (exactly k copies / at least k+1 copies).  Depth-first over normal-form configs;
success when the set of configs is closed and no config has a halting macro transition.
Differences from the Python reproduction in bbchallenge-deciders (all sound, and each only enlarges what can be proved):
  * trailing blank blocks of a half are dropped (the background is blank anyway; no branching on blank items);
  * a block in which the machine provably never leaves (an inner state repeats) is a dead end of the macro machine, not a timeout;
  * any alphabet and any number of states; macro state = 2*q + e (e = side of entry);
  * deterministic limits: configs (max_configs), items per half (max_half), block steps (block_steps) and wall time (secs).
Parameters: b (block size), T (exponent threshold, 2 or more), max_configs, max_half, block_steps, secs.
usage: python3 tools/deciders/repwl3.py <machine string | id> [--b B] [--T T] [--max-configs N] [--cert FILE]
"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
VERSION = 'repwl3-1'
STEP_CAP = 2_000_000


def parse_machine(s):
    """Generic standard-text-format parser: (nstates, nsymbols, T) with T[(q,a)] = None or (write, +1 R / -1 L, next)."""
    rows = s.strip().split('_')
    n, k = len(rows), len(rows[0]) // 3
    T = {}
    for q, r in enumerate(rows):
        for a in range(k):
            c = r[3 * a:3 * a + 3]
            T[(q, a)] = None if c == '---' else (int(c[0]), 1 if c[1] == 'R' else -1, ord(c[2]) - 65)
    return n, k, T


class Blocks:
    """Block macro machine for block size b (search side)."""

    def __init__(self, T, b, step_cap=STEP_CAP):
        self.T, self.b, self.cap = T, b, step_cap
        self.table = [(0,) * b]
        self.index = {self.table[0]: 0}
        self.cache = {}

    def intern(self, blk):
        j = self.index.get(blk)
        if j is None:
            j = len(self.table); self.table.append(blk); self.index[blk] = j
        return j

    def step(self, qs, a):
        """None (halts) | 'loop' | 'timeout' | (new block id, direction, new macro state)."""
        key = (qs, a)
        r = self.cache.get(key)
        if r is not None or key in self.cache:
            return r
        T, b = self.T, self.b
        q = qs >> 1
        cells = list(self.table[a]); pos = 0 if (qs & 1) == 0 else b - 1
        res = 'timeout'
        snap_q, snap_pos, snap_cells = q, pos, tuple(cells); lim = 1
        for step in range(1, self.cap + 1):
            t = T[(q, cells[pos])]
            if t is None:
                res = None; break
            cells[pos], d, q = t
            pos += d
            if pos < 0 or pos >= b:
                res = (self.intern(tuple(cells)), d, 2 * q + (0 if d == 1 else 1)); break
            if q == snap_q and pos == snap_pos and tuple(cells) == snap_cells:
                res = 'loop'; break
            if step == lim:
                snap_q, snap_pos, snap_cells = q, pos, tuple(cells); lim *= 2
        self.cache[key] = res
        return res


def normal(H, Tk):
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


def push(H, w, Tk):
    """Push the block w on the head side of a normal-form half."""
    if H and H[0][0] == w:
        s, k, p = H[0]
        k += 1
        return (((s, Tk, 1) if k >= Tk else (s, k, p)),) + H[1:]
    if w == 0 and not H:
        return ()
    return ((w, 1, 0),) + H


def take(H):
    """(head block, rest) for each case of the half (a plus item gives two cases)."""
    if not H:
        return [(0, ())]
    s, k, p = H[0]
    rest = H[1:]
    exact = (s, (((s, k - 1, 0),) + rest) if k > 1 else rest)
    if p == 0:
        return [exact]
    return [exact, (s, ((s, k, 1),) + rest)]


def decide(string, b=1, T=3, max_configs=50_000, max_half=60, block_steps=STEP_CAP, secs=60.0):
    """Return dict(result, configs, secs, ...).  result: PROVED_NONHALT | HALT_REACHABLE_IN_ABSTRACTION | LIMIT (reason in 'limit')."""
    t0 = time.time()
    nq, nk, Tm = parse_machine(string)
    M = Blocks(Tm, b, block_steps)
    start = (0, 0, (), ())
    seen = {start}
    work = [start]
    ctr = 0

    def out(res, **kw):
        d = {'result': res, 'configs': len(seen), 'secs': round(time.time() - t0, 3), 'b': b, 'T': T, 'blocks': len(M.table)}
        d.update(kw)
        if res == 'PROVED_NONHALT':
            d['cert'] = {'kind': 'repwl3', 'b': b, 'T': T, 'blocks': [list(x) for x in M.table],
                         'configs': [[qs, a, [list(i) for i in L], [list(i) for i in R]] for (qs, a, L, R) in sorted(seen)]}
        return d

    while work:
        qs, a, L, R = work.pop()
        r = M.step(qs, a)
        if r is None:
            return out('HALT_REACHABLE_IN_ABSTRACTION')
        if r == 'timeout':
            return out('LIMIT', limit='block_steps')
        ctr += 1
        if r != 'loop':
            w, d, qs2 = r
            if d == 1:
                P = push(L, w, T)
                nxt = [(qs2, c, P, rest) for c, rest in take(R)]
            else:
                P = push(R, w, T)
                nxt = [(qs2, c, rest, P) for c, rest in take(L)]
            for c in nxt:
                if c not in seen:
                    if len(c[2]) > max_half or len(c[3]) > max_half:
                        return out('LIMIT', limit='max_half')
                    seen.add(c); work.append(c)
        if len(seen) > max_configs:
            return out('LIMIT', limit='max_configs')
        if (ctr & 255) == 0 and time.time() - t0 > secs:
            return out('LIMIT', limit='secs')
    return out('PROVED_NONHALT')


def main():
    import argparse, json
    ap = argparse.ArgumentParser()
    ap.add_argument('machine'); ap.add_argument('--b', type=int, default=1); ap.add_argument('--T', type=int, default=3)
    ap.add_argument('--max-configs', type=int, default=50_000); ap.add_argument('--cert')
    a = ap.parse_args()
    s = a.machine
    if s.isdigit():
        import tm
        s = tm.from_list(int(s))
    r = decide(s, a.b, a.T, a.max_configs)
    cert = r.pop('cert', None)
    print(r)
    if cert:
        import repwl3_check
        ok, msg, _ = repwl3_check.check(s, cert)
        print('independent check:', ok, msg)
        if a.cert: json.dump(cert, open(a.cert, 'w'))


if __name__ == '__main__':
    main()
