"""Independent checker for block CPS with history (kind 'bcps_h').  Shares no code with bcps_h.py / macro.py (uses macro_ref.py).

Certificate: b, n >= 2, hist (0 = none, h = remember h pairs), lru (bool), blocks (table of b-cell blocks, id 0 blank),
symbols (augmented alphabet: [block id, [[macro state, block id], ...]], id 0 = (blank, no history)), SL, SR (n-grams of symbol ids
that may occur in the left / right half tape, read outward from the head).
Claim: from the blank tape in state A the machine never reaches a halting transition.
Argument: the augmented machine (a cell also remembers the last h / the h most recent distinct (macro state, block read) pairs
executed on it) performs exactly the macro steps of the original machine, so a halt of the original would be a halt of the
augmented machine.  For the augmented machine the argument is that of certcheck.py (n-gram CPS): every reachable
configuration has all n-grams of both half tapes in SL / SR; the checker explores every abstract context under that constraint,
requires each new n-gram and each written augmented symbol to be listed, and that no context halts.  A block that never
leaves has no successor.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import tm
import macro_ref
VERSION = 'bcps_h_check-2'


def check(string, cert, max_contexts=5_000_000):
    try:
        if cert.get('kind') != 'bcps_h':
            return False, 'unknown certificate kind', {}
        b = int(cert['b']); n = int(cert['n']); h = int(cert['hist']); lru = bool(cert['lru'])
        if n < 2 or not 1 <= b <= 16 or h < 0:
            return False, 'bad parameters', {}
        T = tm.parse(string)
        blocks = [tuple(x) for x in cert['blocks']]
        if not macro_ref.valid_table(blocks, b):
            return False, 'bad block table', {}
        NB = len(blocks); bidx = {x: i for i, x in enumerate(blocks)}
        syms = [(int(a), tuple((int(p), int(q)) for p, q in hs)) for a, hs in cert['symbols']]
        if len(set(syms)) != len(syms) or not syms or syms[0] != (0, ()):
            return False, 'bad symbol table', {}
        if any(not 0 <= a < NB or len(hs) > max(h, 0) or any(not 0 <= p <= 3 or not 0 <= q < NB for p, q in hs) for a, hs in syms):
            return False, 'symbol out of range', {}
        if h == 0 and any(hs for _, hs in syms):
            return False, 'history present although hist = 0', {}
        sidx = {s: i for i, s in enumerate(syms)}
        N = len(syms)
        SL = {tuple(g) for g in cert['SL']}; SR = {tuple(g) for g in cert['SR']}
        if any(len(g) != n or any(not isinstance(x, int) or not 0 <= x < N for x in g) for g in SL | SR):
            return False, 'malformed n-gram', {}
        z = (0,) * n
        if z not in SL or z not in SR:
            return False, 'blank n-gram missing', {}
        contL = {}; contR = {}
        for g in SL: contL.setdefault(g[:-1], []).append(g[-1])
        for g in SR: contR.setdefault(g[:-1], []).append(g[-1])
        zp = (0,) * (n - 1)
        start = (0, 0, zp, zp)
        seen = {start}; stack = [start]
        while stack:
            q, hd, Lp, Rp = stack.pop()
            a, hs = syms[hd]
            r = macro_ref.macro_step(T, b, q, blocks[a])
            if r[0] == 'halt':
                return False, 'a halting transition is reachable (macro state %d, block %s)' % (q, blocks[a]), {'contexts': len(seen)}
            if r[0] == 'loop':
                continue
            _, nb, d, q2 = r
            if nb not in bidx:
                return False, 'block table not closed: %s' % (nb,), {}
            pair = (q, a)
            if h == 0: nhs = ()
            elif lru: nhs = ((pair,) + tuple(x for x in hs if x != pair))[:h]
            else: nhs = (hs + (pair,))[-h:]
            key = (bidx[nb], nhs)
            if key not in sidx:
                return False, 'symbol table not closed: %s' % (key,), {}
            w = sidx[key]
            if d == 1:
                g = (w,) + Lp
                if g not in SL:
                    return False, 'left n-gram %s is needed but missing' % (g,), {}
                succ = [(q2, Rp[0], g[:n - 1], Rp[1:] + (x,)) for x in contR.get(Rp, ())]
            else:
                g = (w,) + Rp
                if g not in SR:
                    return False, 'right n-gram %s is needed but missing' % (g,), {}
                succ = [(q2, Lp[0], Lp[1:] + (x,), g[:n - 1]) for x in contL.get(Lp, ())]
            for c in succ:
                if c not in seen:
                    seen.add(c); stack.append(c)
                    if len(seen) > max_contexts:
                        return False, 'too many contexts', {}
        return True, 'closed: b=%d n=%d history=%d%s, %d contexts, %d+%d n-grams, %d symbols, %d blocks, no halting context' % (b, n, h, ' LRU' if lru else '', len(seen), len(SL), len(SR), N, NB), {'contexts': len(seen)}
    except (KeyError, ValueError, TypeError, IndexError, AttributeError) as e:
        return False, 'malformed certificate: %s' % (e,), {}
