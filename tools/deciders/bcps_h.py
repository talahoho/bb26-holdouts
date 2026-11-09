"""Block n-gram CPS WITH per-block history (Ligocki's CPS configuration: block size, window, LRU / fixed history), SEARCH side.

block_cps.py (history-free) with the augmented alphabet of ngram_cps.py: a tape symbol is (block, history) where the history
is the last h (macro state, block read) pairs executed on that block position (fixed: last h executions; LRU: the h most
recent distinct pairs).  The augmented machine simulates the original exactly, so non-halting of the augmented machine
proves non-halting of the original.  b = 1 with this module equals ngram_cps.py (checked in the tests).
Certificate (kind 'bcps_h', checked by bcps_h_check.py, which shares no code with this file or macro.py):
  b, n, hist, lru, blocks (macro table), symbols [[block id, [[macro state, block id], ...]], ...], SL, SR.
usage: python3 tools/deciders/bcps_h.py <id|string> b n [--hist H] [--lru] [--max-ctx N] [--secs S] [--cert FILE]
"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import tm
from macro import Macro
VERSION = 'bcps_h-1'


def _hist(hs, lru, h, pair):
    if lru:
        return ((pair,) + tuple(x for x in hs if x != pair))[:h]
    return (hs + (pair,))[-h:] if h else ()


def decide(string, b=2, n=2, hist=0, lru=False, max_ctx=200_000, secs=20.0):
    t0 = time.time()
    M = Macro(tm.parse(string), b)
    syms = [(0, ())]; index = {(0, ()): 0}; stepc = {}

    def step(q, i):
        key = (q, i)
        if key in stepc:
            return stepc[key]
        bid, hs = syms[i]
        r = M.step(q, bid)
        if r is None or r == 'loop':
            res = r
        else:
            nb, d, q2 = r
            s2 = (nb, _hist(hs, lru, hist, (q, bid)))
            j = index.get(s2)
            if j is None:
                j = len(syms); syms.append(s2); index[s2] = j
            res = (j, d, q2)
        stepc[key] = res
        return res

    z = (0,) * n
    SL = {z}; SR = {z}
    contL = {z[:-1]: {0}}; contR = {z[:-1]: {0}}
    waitL = {}; waitR = {}
    zp = (0,) * (n - 1)
    start = (0, 0, zp, zp)
    seen = {start}; work = [start]
    ctr = 0

    def out(res):
        d = {'result': res, 'contexts': len(seen), 'secs': round(time.time() - t0, 3), 'b': b, 'n': n, 'hist': hist, 'lru': lru, 'symbols': len(syms)}
        if res == 'PROVED_NONHALT':
            d['cert'] = {'kind': 'bcps_h', 'b': b, 'n': n, 'hist': hist, 'lru': lru, 'blocks': M.table(),
                         'symbols': [[bid, [list(p) for p in hs]] for bid, hs in syms],
                         'SL': sorted(list(g) for g in SL), 'SR': sorted(list(g) for g in SR)}
        return d

    def add(c):
        if c not in seen:
            seen.add(c); work.append(c)

    while work:
        q, hd, Lp, Rp = work.pop()
        r = step(q, hd)
        if r is None:
            return out('HALT_REACHABLE_IN_ABSTRACTION')
        if r != 'loop':
            w, d, q2 = r
            if d == 1:
                g = (w,) + Lp
                if g not in SL:
                    SL.add(g)
                    cs = contL.setdefault(g[:-1], set())
                    if g[-1] not in cs:
                        cs.add(g[-1])
                        for (q3, nh3, Lp3, nR3) in waitL.get(g[:-1], ()):
                            add((q3, nh3, Lp3[1:] + (g[-1],), nR3))
                nL = g[:n - 1]; nh = Rp[0]
                waitR.setdefault(Rp, []).append((q2, nh, nL, Rp))
                for x in tuple(contR.get(Rp, ())):
                    add((q2, nh, nL, Rp[1:] + (x,)))
            else:
                g = (w,) + Rp
                if g not in SR:
                    SR.add(g)
                    cs = contR.setdefault(g[:-1], set())
                    if g[-1] not in cs:
                        cs.add(g[-1])
                        for (q3, nh3, nL3, Rp3) in waitR.get(g[:-1], ()):
                            add((q3, nh3, nL3, Rp3[1:] + (g[-1],)))
                nR = g[:n - 1]; nh = Lp[0]
                waitL.setdefault(Lp, []).append((q2, nh, Lp, nR))
                for x in tuple(contL.get(Lp, ())):
                    add((q2, nh, Lp[1:] + (x,), nR))
        ctr += 1
        if len(seen) > max_ctx or ((ctr & 1023) == 0 and time.time() - t0 > secs):
            return out('LIMIT')
    return out('PROVED_NONHALT')


def main():
    import argparse, json
    ap = argparse.ArgumentParser()
    ap.add_argument('machine'); ap.add_argument('b', type=int); ap.add_argument('n', type=int)
    ap.add_argument('--hist', type=int, default=0); ap.add_argument('--lru', action='store_true')
    ap.add_argument('--max-ctx', type=int, default=200_000); ap.add_argument('--secs', type=float, default=20.0)
    ap.add_argument('--cert')
    a = ap.parse_args()
    s = a.machine
    if s.isdigit(): s = tm.from_list(int(s))
    r = decide(tm.validate(s), a.b, a.n, a.hist, a.lru, a.max_ctx, a.secs)
    cert = r.pop('cert', None)
    print(r)
    if cert:
        import bcps_h_check
        print('independent check:', bcps_h_check.check(s, cert)[:2])
        if a.cert: json.dump(cert, open(a.cert, 'w'))


if __name__ == '__main__':
    main()
