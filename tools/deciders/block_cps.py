"""Block (macro-cell) n-gram Closed Position Set decider for k-symbol machines, with certificate.

n-gram CPS (ngram_cps.py) run on the BLOCK MACRO MACHINE (macro.py): the tape is cut into blocks of b cells, a macro
step runs the real machine inside the block under the head until it leaves it.  Larger b with small n abstracts the
tape far more coarsely than the plain machine with large n for far less work (the n-gram sets are over 6^b-ary symbols,
but only blocks that actually occur are interned).  b = 1 is the plain history-free n-gram CPS.

Sound proof of NON-HALTING when it succeeds (certificate re-checked by block_cps_check.py, which shares no code with this
file or with macro.py).  A failure proves nothing.  The abstract context is (macro state, head block, n-1 blocks to the
left, n-1 blocks to the right, read outward); the certificate lists the n-grams of blocks that may occur in each half.

Search: a semi-naive worklist.  A context that moves right needs every continuation x with (right prefix + x) in SR; it is
registered as a waiter on that prefix and is re-woken only when a new continuation appears (no repeated full passes).
usage: python3 tools/deciders/block_cps.py <machine string | id> b n [--max-ctx N] [--secs S] [--cert FILE]
"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import tm
from macro import Macro
VERSION = 'block_cps-1'


def decide(string, b=2, n=2, max_ctx=200_000, secs=20.0):
    """Return dict(result, contexts, secs, cert).  result: PROVED_NONHALT | HALT_REACHABLE_IN_ABSTRACTION | LIMIT."""
    t0 = time.time()
    M = Macro(tm.parse(string), b)
    z = (0,) * n
    SL = {z}; SR = {z}
    contL = {z[:-1]: {0}}; contR = {z[:-1]: {0}}
    waitL = {}; waitR = {}      # prefix -> list of waiting contexts' data
    zp = (0,) * (n - 1)
    start = (0, 0, zp, zp)
    seen = {start}; work = [start]
    ctr = 0

    def out(res):
        d = {'result': res, 'contexts': len(seen), 'secs': round(time.time() - t0, 3), 'b': b, 'n': n}
        if res == 'PROVED_NONHALT':
            d['cert'] = {'kind': 'block_cps', 'b': b, 'n': n, 'blocks': M.table(),
                         'SL': sorted(list(g) for g in SL), 'SR': sorted(list(g) for g in SR)}
        return d

    def add(c):
        if c not in seen:
            seen.add(c); work.append(c)

    while work:
        q, hd, Lp, Rp = work.pop()
        r = M.step(q, hd)
        if r is None:
            return out('HALT_REACHABLE_IN_ABSTRACTION')
        if r != 'loop':
            w, d, q2 = r
            if d == 1:                                   # the written block joins the left half
                g = (w,) + Lp
                if g not in SL:
                    SL.add(g)
                    cs = contL.setdefault(g[:-1], set())
                    if g[-1] not in cs:
                        cs.add(g[-1])
                        for (q3, nh3, Lp3, nR3) in waitL.get(g[:-1], ()):   # contexts that moved left and wait for a left continuation
                            add((q3, nh3, Lp3[1:] + (g[-1],), nR3))
                nL = g[:n - 1]; nh = Rp[0]
                waitR.setdefault(Rp, []).append((q2, nh, nL, Rp))
                for x in tuple(contR.get(Rp, ())):
                    add((q2, nh, nL, Rp[1:] + (x,)))
            else:                                        # the written block joins the right half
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
    ap.add_argument('--max-ctx', type=int, default=200_000); ap.add_argument('--secs', type=float, default=20.0)
    ap.add_argument('--cert')
    a = ap.parse_args()
    s = a.machine
    if s.isdigit(): s = tm.from_list(int(s))
    r = decide(tm.validate(s), a.b, a.n, a.max_ctx, a.secs)
    cert = r.pop('cert', None)
    print(r)
    if cert:
        import block_cps_check
        ok, msg, _ = block_cps_check.check(s, cert)
        print('independent check:', ok, msg)
        if a.cert: json.dump(cert, open(a.cert, 'w'))


if __name__ == '__main__':
    main()
