"""Independent checker for FAR / generalised FAR certificates (kind 'far').  Shares no code with far.py.

Certificate: d (states), alpha, beta (0/1 vectors of length d), L[s], R[s] (0/1 d x d matrices, s = 0..5),
B[q][a] (0/1 d x d matrices), flags shared (L == R) and det (all L[s], R[s] functions, alpha a unit vector).

Claim proved when check() accepts: from the blank tape in state A the machine never reads a halting transition.

Argument.  For a configuration (q, u, a, v): u = u_1 ... u_k is the left half written left to right (u_k is next to the head),
v = v_1 ... v_m the right half written left to right (v_1 is next to the head); both are followed/preceded by infinitely
many blanks.  Put x(u) = alpha L_{u_1} ... L_{u_k}, y(v) = R_{v_1} ... R_{v_m} beta and
W(q,u,a,v) = x(u) B[q][a] y(v) over the Boolean semiring.  alpha L_0 = alpha and R_0 beta = beta make
W independent of the number of blanks beyond the visible part, so W is well defined for the infinite tape.
(1) W(start) = alpha B[A][0] beta = 1.   (2) B[q][a] = 0 for every halting cell (q,a) with a on the tape alphabet.
(3) Right move to (w, R, q2): the successor has W' = x(u) L_w B[q2][b] y(v') where v = b v'; and W = x(u) B[q][a] R_b y(v').
    B[q][a] R_b <= L_w B[q2][b] entrywise gives W <= W'.   Left move: u = u' c, successor W' = x(u') B[q2][c] R_w y(v),
    W = x(u') L_c B[q][a] y(v); L_c B[q][a] <= B[q2][c] R_w gives W <= W'.  By induction every reachable
    configuration has W = 1, so it is not a halting cell.  Symbols that can never be on the tape (not blank, never written)
    need no conditions.  Everything above is a finite set of matrix inequalities, checked directly below.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import tm
VERSION = 'far_check-1'


def _mul(X, Y):
    d = len(X)
    return [[1 if any(X[i][k] and Y[k][j] for k in range(d)) else 0 for j in range(d)] for i in range(d)]


def _le(X, Y):
    return all(X[i][j] <= Y[i][j] for i in range(len(X)) for j in range(len(X)))


def _vm(v, M):    # row vector times matrix
    d = len(v)
    return [1 if any(v[i] and M[i][j] for i in range(d)) else 0 for j in range(d)]


def _mv(M, v):    # matrix times column vector
    d = len(v)
    return [1 if any(M[i][j] and v[j] for j in range(d)) else 0 for i in range(d)]


def check(string, cert):
    """Return (ok, message, stats)."""
    try:
        if cert.get('kind') != 'far':
            return False, 'unknown certificate kind', {}
        d = int(cert['d'])
        if not 1 <= d <= 64:
            return False, 'bad dimension', {}
        T = tm.parse(string)
        bit = lambda x: x in (0, 1)
        al = [int(x) for x in cert['alpha']]; be = [int(x) for x in cert['beta']]
        L = [[[int(x) for x in row] for row in M] for M in cert['L']]
        R = [[[int(x) for x in row] for row in M] for M in cert['R']]
        B = [[[[int(x) for x in row] for row in M] for M in qrow] for qrow in cert['B']]
        if len(al) != d or len(be) != d or len(L) != 6 or len(R) != 6 or len(B) != 2 or any(len(x) != 6 for x in B):
            return False, 'malformed certificate (shape)', {}
        mats = L + R + [M for qrow in B for M in qrow]
        if any(len(M) != d or any(len(r) != d for r in M) for M in mats):
            return False, 'malformed certificate (matrix shape)', {}
        if not all(bit(x) for x in al + be) or not all(bit(x) for M in mats for r in M for x in r):
            return False, 'entries must be 0 or 1', {}
        if cert.get('shared') and L != R:
            return False, 'certificate claims one shared automaton but L != R', {}
        occ = {0}
        for r in T.values():
            if r is not None:
                occ.add(r[0])
        if cert.get('det'):
            for M in [L[s] for s in occ] + [R[s] for s in occ]:
                if any(sum(r) != 1 for r in M):
                    return False, 'certificate claims a deterministic automaton but a matrix is not a function', {}
            if sum(al) != 1:
                return False, 'certificate claims a deterministic automaton but alpha is not a unit vector', {}
        # blank background
        if _vm(al, L[0]) != al:
            return False, 'alpha L_0 != alpha', {}
        if _mv(R[0], be) != be:
            return False, 'R_0 beta != beta', {}
        # start has weight 1
        if not any(_vm(al, B[0][0])[j] and be[j] for j in range(d)):
            return False, 'the start configuration has weight 0', {}
        n = 0
        for q in range(2):
            for a in sorted(occ):
                r = T[(q, a)]
                if r is None:
                    if any(x for row in B[q][a] for x in row):
                        return False, 'halting cell (%s,%d) has non-zero weight' % ('AB'[q], a), {}
                    continue
                w, dr, q2 = r
                if w not in occ:
                    return False, 'internal: written symbol outside the alphabet', {}
                for b in sorted(occ):
                    if dr == 1:
                        lhs = _mul(B[q][a], R[b]); rhs = _mul(L[w], B[q2][b])
                    else:
                        lhs = _mul(L[b], B[q][a]); rhs = _mul(B[q2][b], R[w])
                    n += 1
                    if not _le(lhs, rhs):
                        return False, 'inequality fails for cell (%s,%d) with %s symbol %d' % ('AB'[q], a, 'next' if dr == 1 else 'previous', b), {}
        return True, 'closed: d=%d, %s, %s, %d inequalities hold, halting cells have weight 0' % (
            d, 'one shared automaton' if cert.get('shared') else 'separate left/right automata', 'deterministic' if cert.get('det') else 'nondeterministic', n), {'d': d, 'inequalities': n}
    except (KeyError, ValueError, TypeError, IndexError) as e:
        return False, 'malformed certificate: %s' % (e,), {}
