"""Independent certificate checker for n-gram closed position set (CPS) proofs.

This module shares NO code with the search (ngram_cps.py); it only needs the machine string.  It is small on
purpose: a bug here would invalidate every Proved verdict, so keep it readable.

Certificate (JSON-able dict):
  kind     'ngram_cps'
  n        n-gram length, >= 2
  hist     0 = plain machine; h >= 1 = every cell remembers the last h (state, symbol) pairs executed on it
  lru      false: fixed history (last h executions, oldest dropped)
           true : LRU history (distinct pairs, most recent first, at most h of them; h = 12 keeps all)
  symbols  list of [value, [[state, read], ...]]: the augmented tape alphabet, index = symbol id; id 0 = blank
  SL, SR   sorted lists of n-grams (lists of symbol ids): every n-gram that may occur in the left / right
           half-tape, read outward from the head

Claim proved if check() returns ok: starting from the blank tape in state A the machine never reaches a
halting transition.  Argument: an abstract context is (state, head symbol, n-1 cells to the left, n-1 cells to
the right, outward from the head).  Every real configuration reachable from the start has all n-grams of both
half-tapes in SL / SR (induction: the start does, and one step adds at most one new n-gram to the half-tape that
receives the written cell).  The checker explores every abstract context reachable under that constraint,
requires that each step's new n-gram is already in SL / SR, and that no context is halting.
"""
import sys, os, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import tm
VERSION = 'certcheck-1'


def _new_hist(hist, lru, h, q, v):
    pair = (q, v)
    if lru:
        return ((pair,) + tuple(x for x in hist if x != pair))[:h]
    return (hist + (pair,))[-h:] if h else ()


def check(string, cert, max_contexts=5_000_000):
    """Return (ok, message, stats)."""
    try:
        if cert.get('kind') != 'ngram_cps':
            return False, 'unknown certificate kind', {}
        n = int(cert['n']); h = int(cert['hist']); lru = bool(cert['lru'])
        if n < 2:
            return False, 'n must be >= 2', {}
        T = tm.parse(string)
        syms = [(int(v), tuple((int(a), int(b)) for a, b in hs)) for v, hs in cert['symbols']]
        if len(set(syms)) != len(syms):
            return False, 'duplicate symbols in the table', {}
        if not syms or syms[0] != (0, ()):
            return False, 'symbol 0 must be the blank with empty history', {}
        index = {s: i for i, s in enumerate(syms)}
        if h == 0 and any(hs for _, hs in syms):
            return False, 'history present although hist = 0', {}
        SL = {tuple(g) for g in cert['SL']}; SR = {tuple(g) for g in cert['SR']}
        N = len(syms)
        if any(len(g) != n or any(not 0 <= x < N for x in g) for g in SL | SR):
            return False, 'malformed n-gram', {}
        z = (0,) * n
        if z not in SL or z not in SR:
            return False, 'blank n-gram missing (the infinite blank background is not covered)', {}
        contL = {}; contR = {}
        for g in SL: contL.setdefault(g[:-1], []).append(g[-1])
        for g in SR: contR.setdefault(g[:-1], []).append(g[-1])

        def step(q, i):
            v, hs = syms[i]
            r = T[(q, v)]
            if r is None:
                return None
            w, d, q2 = r
            j = index.get((w, _new_hist(hs, lru, h, q, v)))
            if j is None:
                raise KeyError('symbol table not closed: write %d with history of (%d,%d)' % (w, q, v))
            return j, d, q2

        zp = (0,) * (n - 1)
        start = (0, 0, zp, zp)
        seen = {start}; stack = [start]
        while stack:
            q, hd, Lp, Rp = stack.pop()
            r = step(q, hd)
            if r is None:
                return False, 'a halting transition is reachable in the abstraction (state %s, symbol %s)' % ('AB'[q], syms[hd]), {'contexts': len(seen)}
            w, d, q2 = r
            if d == 1:
                g = (w,) + Lp
                if g not in SL:
                    return False, 'left n-gram %s is needed but missing' % (g,), {'contexts': len(seen)}
                nL = g[:n - 1]; nh = Rp[0]
                succ = [(q2, nh, nL, Rp[1:] + (x,)) for x in contR.get(Rp, ())]
            else:
                g = (w,) + Rp
                if g not in SR:
                    return False, 'right n-gram %s is needed but missing' % (g,), {'contexts': len(seen)}
                nR = g[:n - 1]; nh = Lp[0]
                succ = [(q2, nh, Lp[1:] + (x,), nR) for x in contL.get(Lp, ())]
            for c in succ:
                if c not in seen:
                    seen.add(c); stack.append(c)
                    if len(seen) > max_contexts:
                        return False, 'too many contexts', {'contexts': len(seen)}
        return True, 'closed: %d contexts, %d left and %d right n-grams, %d symbols, no halting context' % (len(seen), len(SL), len(SR), N), {'contexts': len(seen), 'SL': len(SL), 'SR': len(SR), 'symbols': N}
    except (KeyError, ValueError, TypeError, IndexError) as e:
        return False, 'malformed certificate: %s' % (e,), {}
