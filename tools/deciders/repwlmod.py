"""RepWL with modular exponents ("RepWL-mod"), for k-symbol machines with any number of states.  Certificate kind 'repwlmod', re-checked by repwlmod_check.py
(shares no code with this file).  A failure proves nothing.

This is the variant I designed before finding mxdys' RWL_mod source (which turned out to be a different decider: blockdfa.py).  The interpretation was:
RepWL (repwl3.py) loses all count information above the exponent threshold T (B^k, k >= T, becomes B^T+); a *modular* counter keeps the residue instead.
A half tape is a list of items over ONE block B of b cells:
  * exact item   (s, k, 0), 1 <= k < T:       exactly k copies of the block s;
  * modular item (s, r, 1), 0 <= r < m:       c copies with c >= T and c = r (mod m)   (m = 1: B^T+, i.e. plain RepWL).
Rules (every one maps to a superset of the tape set or the same set):
  * adjacent items of the same block merge: exact+exact = n copies (exact if n < T, else the modular item with residue n mod m); exact+modular and
    modular+modular add the residues (the lower bound T stays valid);  trailing blank blocks are dropped;
  * taking one block from a modular item (s, r, 1): the rest is the modular item (s, r-1 mod m) (copies c >= T+1), and when r = T (mod m) there is a second case,
    c = T exactly, rest = exactly T-1 copies; with m = 1 this is exactly repwl3's two-way branching.
Search, macro step (block simulation with dead-end detection), normal form of the pushed block, closure and success condition are as in repwl3.py.
What it adds over repwl3: parity / periodic structure of long runs (a half of the form B^(odd) ... vs B^(even) ...) is kept apart, so a counter that is incremented
by 2 per sweep and checked for parity does not smear into B^T+.  What it still cannot do: anything that needs the middle of a half or the exact size of a count above T.
Parameters: b (block size), T (threshold >= 2), m (modulus >= 1), max_configs, max_half, block_steps, secs.
usage: python3 tools/deciders/repwlmod.py <machine string | id> [--b B] [--T T] [--m M] [--max-configs N] [--cert FILE]
"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import repwl3
VERSION = 'repwlmod-1'


def cnt(s, n, T, m):
    """Item for n >= 1 copies of block s."""
    return (s, n, 0) if n < T else (s, n % m, 1)


def merge(a, b, T, m):
    """Merge two items of the same block (a nearer the head)."""
    s, x, p = a; _, y, q = b
    if p == 0 and q == 0: return cnt(s, x + y, T, m)
    if p == 0: return (s, (y + x) % m, 1)
    if q == 0: return (s, (x + y) % m, 1)
    return (s, (x + y) % m, 1)


def normal(H, T, m):
    out = []
    for it in H:
        if out and out[-1][0] == it[0]: out[-1] = merge(out[-1], it, T, m)
        else: out.append(it)
    while out and out[-1][0] == 0: out.pop()
    return tuple(out)


def push(H, w, T, m):
    if H and H[0][0] == w: return (merge((w, 1, 0), H[0], T, m),) + H[1:]
    if w == 0 and not H: return ()
    return ((w, 1, 0),) + H


def take(H, T, m):
    if not H: return [(0, ())]
    s, k, p = H[0]; rest = H[1:]
    if p == 0: return [(s, ((s, k - 1, 0),) + rest if k > 1 else rest)]
    out = []
    if T % m == k: out.append((s, ((s, T - 1, 0),) + rest))
    out.append((s, ((s, (k - 1) % m, 1),) + rest))
    return out


def decide(string, b=1, T=3, m=2, max_configs=50_000, max_half=60, block_steps=repwl3.STEP_CAP, secs=60.0):
    """dict(result, ...): PROVED_NONHALT | HALT_REACHABLE_IN_ABSTRACTION | LIMIT (reason in 'limit')."""
    t0 = time.time()
    nq, nk, Tm = repwl3.parse_machine(string)
    M = repwl3.Blocks(Tm, b, block_steps)
    start = (0, 0, (), ()); seen = {start}; work = [start]; ctr = 0

    def out(res, **kw):
        d = {'result': res, 'configs': len(seen), 'secs': round(time.time() - t0, 3), 'b': b, 'T': T, 'm': m, 'blocks': len(M.table)}
        d.update(kw)
        if res == 'PROVED_NONHALT':
            d['cert'] = {'kind': 'repwlmod', 'b': b, 'T': T, 'm': m, 'blocks': [list(x) for x in M.table],
                         'configs': [[qs, a, [list(i) for i in L], [list(i) for i in R]] for (qs, a, L, R) in sorted(seen)]}
        return d

    while work:
        qs, a, L, R = work.pop()
        r = M.step(qs, a)
        if r is None: return out('HALT_REACHABLE_IN_ABSTRACTION')
        if r == 'timeout': return out('LIMIT', limit='block_steps')
        ctr += 1
        if r != 'loop':
            w, d, qs2 = r
            if d == 1:
                P = push(L, w, T, m); nxt = [(qs2, c, P, rest) for c, rest in take(R, T, m)]
            else:
                P = push(R, w, T, m); nxt = [(qs2, c, rest, P) for c, rest in take(L, T, m)]
            for c in nxt:
                if c not in seen:
                    if len(c[2]) > max_half or len(c[3]) > max_half: return out('LIMIT', limit='max_half')
                    seen.add(c); work.append(c)
        if len(seen) > max_configs: return out('LIMIT', limit='max_configs')
        if (ctr & 255) == 0 and time.time() - t0 > secs: return out('LIMIT', limit='secs')
    return out('PROVED_NONHALT')


def main():
    import argparse, json
    ap = argparse.ArgumentParser()
    ap.add_argument('machine'); ap.add_argument('--b', type=int, default=1); ap.add_argument('--T', type=int, default=3); ap.add_argument('--m', type=int, default=2)
    ap.add_argument('--max-configs', type=int, default=50_000); ap.add_argument('--cert')
    a = ap.parse_args(); s = a.machine
    if s.isdigit():
        import tm
        s = tm.from_list(int(s))
    r = decide(s, a.b, a.T, a.m, a.max_configs); cert = r.pop('cert', None); print(r)
    if cert:
        import repwlmod_check
        ok, msg, _ = repwlmod_check.check(s, cert); print('independent check:', ok, msg)
        if a.cert: json.dump(cert, open(a.cert, 'w'))


if __name__ == '__main__':
    main()
