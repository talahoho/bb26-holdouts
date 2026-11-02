"""Independent checker for block n-gram CPS certificates (kind 'block_cps').  Shares no code with block_cps.py / macro.py
(it uses macro_ref.py, the reference macro step that no search imports).

Certificate: b (block size), n (>= 2), blocks (symbol table: id -> tuple of b cells, id 0 all blank), SL, SR (n-grams of
block ids that may occur in the left / right half-tape, read outward from the head).

Claim proved when check() accepts: from the blank tape in state A the machine never reaches a halting transition.
Argument: as for certcheck.py (n-gram CPS) but over the block macro machine of macro_ref.py.  An abstract context is
(macro state, head block, n-1 blocks to the left, n-1 blocks to the right, outward).  Every real configuration reachable
from the start, seen through the block cut (head on the left edge of block 0), has all n-grams of both half-tapes in
SL / SR (one macro step adds at most one n-gram to the half that receives the written block); the checker explores every
context reachable under that constraint, requires every needed n-gram to be listed, and that no context's block makes
the machine halt.  A block in which the machine cycles forever has no successor (the real run stays there).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import tm
import macro_ref
VERSION = 'block_cps_check-1'


def check(string, cert, max_contexts=5_000_000):
    """Return (ok, message, stats)."""
    try:
        if cert.get('kind') != 'block_cps':
            return False, 'unknown certificate kind', {}
        b = int(cert['b']); n = int(cert['n'])
        if n < 2 or not 1 <= b <= 8:
            return False, 'need n >= 2 and 1 <= b <= 8', {}
        T = tm.parse(string)
        blocks = [tuple(x) for x in cert['blocks']]
        if not macro_ref.valid_table(blocks, b):
            return False, 'bad block table', {}
        bidx = {x: i for i, x in enumerate(blocks)}
        N = len(blocks)
        SL = {tuple(g) for g in cert['SL']}; SR = {tuple(g) for g in cert['SR']}
        if any(len(g) != n or any(not isinstance(x, int) or not 0 <= x < N for x in g) for g in SL | SR):
            return False, 'malformed n-gram', {}
        z = (0,) * n
        if z not in SL or z not in SR:
            return False, 'blank n-gram missing (the infinite blank background is not covered)', {}
        contL = {}; contR = {}
        for g in SL: contL.setdefault(g[:-1], []).append(g[-1])
        for g in SR: contR.setdefault(g[:-1], []).append(g[-1])
        zp = (0,) * (n - 1)
        start = (0, 0, zp, zp)
        seen = {start}; stack = [start]
        while stack:
            q, hd, Lp, Rp = stack.pop()
            r = macro_ref.macro_step(T, b, q, blocks[hd])
            if r[0] == 'halt':
                return False, 'a halting transition is reachable in the abstraction (macro state %d, block %s)' % (q, blocks[hd]), {'contexts': len(seen)}
            if r[0] == 'loop':
                continue
            _, nb, d, q2 = r
            if nb not in bidx:
                return False, 'block table not closed: %s' % (nb,), {'contexts': len(seen)}
            w = bidx[nb]
            if d == 1:
                g = (w,) + Lp
                if g not in SL:
                    return False, 'left n-gram %s is needed but missing' % (g,), {'contexts': len(seen)}
                succ = [(q2, Rp[0], g[:n - 1], Rp[1:] + (x,)) for x in contR.get(Rp, ())]
            else:
                g = (w,) + Rp
                if g not in SR:
                    return False, 'right n-gram %s is needed but missing' % (g,), {'contexts': len(seen)}
                succ = [(q2, Lp[0], Lp[1:] + (x,), g[:n - 1]) for x in contL.get(Lp, ())]
            for c in succ:
                if c not in seen:
                    seen.add(c); stack.append(c)
                    if len(seen) > max_contexts:
                        return False, 'too many contexts', {'contexts': len(seen)}
        return True, 'closed: b=%d n=%d, %d contexts, %d left and %d right n-grams, %d blocks, no halting context' % (b, n, len(seen), len(SL), len(SR), N), {'contexts': len(seen)}
    except (KeyError, ValueError, TypeError, IndexError) as e:
        return False, 'malformed certificate: %s' % (e,), {}
