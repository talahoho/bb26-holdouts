"""n-gram Closed Position Set decider for BB(2,6), with optional per-cell transition history.

Sound proof of NON-HALTING when it succeeds (the certificate is re-checked by certcheck.py, which shares no code).
A failure proves nothing.  Generalises the project's earlier tools/legacy/ngramcps.py (history-free) in three ways:
  * history: every cell remembers the last h (state, symbol) pairs executed on it (fixed) or the h most recent
    distinct pairs (LRU), as in Coq-BB5's augmented NGramCPS.  The augmented machine simulates the original one
    exactly, so non-halting of the augmented machine implies non-halting of the original.
  * a certificate is produced (the n-gram sets and the symbol table);
  * a work budget (contexts, seconds) instead of an unbounded loop.

usage: python3 tools/deciders/ngram_cps.py <machine string | file | id> n [--hist H] [--lru] [--max-ctx N] [--secs S]
"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import tm
from certcheck import _new_hist
VERSION = 'ngram_cps-1'


class Budget(Exception):
    pass


def decide(string, n, hist=0, lru=False, max_ctx=400_000, secs=60.0):
    """Return dict(result, contexts, secs, cert).  result: PROVED_NONHALT | HALT_REACHABLE_IN_ABSTRACTION | LIMIT."""
    t0 = time.time()
    T = tm.parse(string)
    syms = [(0, ())]; index = {(0, ()): 0}
    trans = {}

    def step(q, i):
        key = (q, i)
        r = trans.get(key)
        if r is None:
            v, hs = syms[i]
            rr = T[(q, v)]
            if rr is None:
                r = False
            else:
                w, d, q2 = rr
                s2 = (w, _new_hist(hs, lru, hist, q, v))
                j = index.get(s2)
                if j is None:
                    j = len(syms); syms.append(s2); index[s2] = j
                r = (j, d, q2)
            trans[key] = r
        return r or None

    z = (0,) * n
    SL = {z}; SR = {z}
    contL = {z[:-1]: {0}}; contR = {z[:-1]: {0}}
    zp = (0,) * (n - 1)
    start = (0, 0, zp, zp)
    seen = {start}
    work = [start]
    ctr = 0
    changed = True

    def out(res):
        d = {'result': res, 'contexts': len(seen), 'secs': round(time.time() - t0, 3), 'n': n, 'hist': hist, 'lru': lru}
        if res == 'PROVED_NONHALT':
            d['cert'] = {'kind': 'ngram_cps', 'n': n, 'hist': hist, 'lru': lru,
                         'symbols': [[v, [list(p) for p in hs]] for v, hs in syms],
                         'SL': sorted(list(g) for g in SL), 'SR': sorted(list(g) for g in SR)}
        return d

    # Fixed point.  Continuation sets only grow, so a context already expanded can gain successors later; the
    # outer loop therefore repeats full passes until nothing changes (simple and robust; see GAPS.md for speed-ups).
    while changed:
        changed = False
        for cfg in list(seen):
            q, hd, Lp, Rp = cfg
            r = step(q, hd)
            if r is None:
                return out('HALT_REACHABLE_IN_ABSTRACTION')
            w, d, q2 = r
            if d == 1:
                g = (w,) + Lp
                if g not in SL:
                    SL.add(g); contL.setdefault(g[:-1], set()).add(g[-1]); changed = True
                nL = g[:n - 1]; nh = Rp[0]
                for x in tuple(contR.get(Rp, ())):
                    c = (q2, nh, nL, Rp[1:] + (x,))
                    if c not in seen:
                        seen.add(c); changed = True
            else:
                g = (w,) + Rp
                if g not in SR:
                    SR.add(g); contR.setdefault(g[:-1], set()).add(g[-1]); changed = True
                nR = g[:n - 1]; nh = Lp[0]
                for x in tuple(contL.get(Lp, ())):
                    c = (q2, nh, Lp[1:] + (x,), nR)
                    if c not in seen:
                        seen.add(c); changed = True
            ctr += 1
            if len(seen) > max_ctx or ((ctr & 1023) == 0 and time.time() - t0 > secs):
                return out('LIMIT')
    return out('PROVED_NONHALT')


def main():
    import argparse, json
    ap = argparse.ArgumentParser()
    ap.add_argument('machine'); ap.add_argument('n', type=int)
    ap.add_argument('--hist', type=int, default=0); ap.add_argument('--lru', action='store_true')
    ap.add_argument('--max-ctx', type=int, default=400_000); ap.add_argument('--secs', type=float, default=60.0)
    ap.add_argument('--cert', help='write the certificate here')
    a = ap.parse_args()
    s = a.machine
    if s.isdigit(): s = tm.from_list(int(s))
    elif os.path.exists(s): s = open(s).readline().strip()
    r = decide(tm.validate(s), a.n, a.hist, a.lru, a.max_ctx, a.secs)
    cert = r.pop('cert', None)
    print(r)
    if cert:
        import certcheck
        ok, msg, _ = certcheck.check(s, cert)
        print('independent check:', ok, msg)
        if a.cert: json.dump(cert, open(a.cert, 'w'))


if __name__ == '__main__':
    main()
