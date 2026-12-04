"""Finite Automata Reduction (FAR) and generalised FAR for k-symbol machines, searched with a SAT solver.

Sound proof of NON-HALTING when it succeeds (certificate re-checked by far_check.py, which shares no code with this
file).  A failure proves nothing.

Formulation (forward invariant; the complement of the co-CTL language used in the BB(5) literature)
  Write the left half u = u_1 ... u_k left to right (u_k is next to the head) and the right half v = v_1 ... v_m left to
  right (v_1 is next to the head).  The left half is read by the matrices L_s from its far end towards the head, the
  right half by the matrices R_s from the head outwards.  With 0/1 matrices over the Boolean semiring and vectors
      x(u) = alpha L_u1 ... L_uk          (row)      y(v) = R_v1 ... R_vm beta   (column)
  a configuration (q, u, a, v) (state q, head symbol a, halves u and v) has weight  W = x(u) B[q,a] y(v)  in {0, 1}.
  The set C = {W = 1} is regular.  The certificate says: W(start) = 1, W(halting cell) = 0, and one machine step never
  decreases W.  Because the tape is blank beyond the written part, alpha L_0 = alpha and R_0 beta = beta (so that the
  infinite blank background has a well-defined weight).  The step conditions are finite matrix inequalities:
      right move (q,a) -> (w,R,q2), every symbol b that can occur:   B[q,a] R_b  <=  L_w B[q2,b]
      left  move (q,a) -> (w,L,q2), every symbol c that can occur:   L_c B[q,a]  <=  B[q2,c] R_w
  (<= is entrywise on Boolean matrices, products are Boolean).  Then every reachable configuration has W = 1, so no
  halting cell is ever read.
  Modes:
    shared=True   L = R : ONE automaton reads the whole tape word  u [q,a] v  left to right (the classic FAR shape)
    shared=False  independent L and R: "generalised FAR" (two automata, one per half tape)
    det=True      every L_s / R_s is a function (one 1 per row) and alpha is a unit vector: the DFA case; the default
                  (False) is the NFA case, a strictly larger family for the same number of states d.
The search encodes all conditions as one SAT instance (variables: matrix entries; Tseitin variables for the products),
bounded by a conflict budget so results are reproducible and independent of machine load.
"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import tm
VERSION = 'far-1'


def available():
    try:
        import pysat.solvers  # noqa: F401
        return True, ''
    except Exception as e:  # pragma: no cover
        return False, 'python-sat is not installed (pip install python-sat): %s' % e


def occurring(T):
    """Symbols that can ever be on the tape: the blank and everything a non-halting transition writes."""
    return sorted({0} | {r[0] for r in T.values() if r is not None})


def decide(string, d=2, shared=False, det=False, conflicts=100_000, secs=60.0):
    """Return dict(result, ...).  result: PROVED_NONHALT | NO_AUTOMATON (UNSAT: none with d states) | LIMIT."""
    from pysat.solvers import Glucose4
    t0 = time.time()
    T = tm.parse(string)
    occ = occurring(T)
    cnt = [0]
    cl = []

    def nv():
        cnt[0] += 1
        return cnt[0]

    Lm = {s: [[nv() for _ in range(d)] for _ in range(d)] for s in occ}
    Rm = Lm if shared else {s: [[nv() for _ in range(d)] for _ in range(d)] for s in occ}
    al = [nv() for _ in range(d)]
    be = [nv() for _ in range(d)]
    B = {(q, a): [[nv() for _ in range(d)] for _ in range(d)] for q in range(2) for a in occ}
    rng = range(d)

    if det:
        for M in list(Lm.values()) + ([] if shared else list(Rm.values())):
            for i in rng:
                cl.append([M[i][j] for j in rng])
                for j in rng:
                    for j2 in range(j + 1, d):
                        cl.append([-M[i][j], -M[i][j2]])
        cl.append(list(al))
        for i in rng:
            for i2 in range(i + 1, d):
                cl.append([-al[i], -al[i2]])
        cl.append([al[0]])                       # symmetry breaking: the start state is state 0

    # blank background: alpha L_0 = alpha  and  R_0 beta = beta
    for j in rng:
        ts = []
        for i in rng:
            t = nv(); ts.append(t)
            cl += [[-t, al[i]], [-t, Lm[0][i][j]], [t, -al[i], -Lm[0][i][j]], [-t, al[j]]]
        cl.append([-al[j]] + ts)
    for i in rng:
        ts = []
        for j in rng:
            t = nv(); ts.append(t)
            cl += [[-t, Rm[0][i][j]], [-t, be[j]], [t, -Rm[0][i][j], -be[j]], [-t, be[i]]]
        cl.append([-be[i]] + ts)
    # start: alpha B[A,0] beta = 1
    ss = []
    for i in rng:
        for j in rng:
            s = nv(); ss.append(s)
            cl += [[-s, al[i]], [-s, B[(0, 0)][i][j]], [-s, be[j]]]
    cl.append(ss)
    # halting cells (of occurring symbols) have weight 0
    for q in range(2):
        for a in occ:
            if T[(q, a)] is None:
                for i in rng:
                    for j in rng:
                        cl.append([-B[(q, a)][i][j]])

    prodR = {}   # (w, q2, b)  -> P[i][m][j] = L_w[i][m] & B[q2,b][m][j]
    prodL = {}   # (c, q2, w)  -> Q[i][m][j] = B[q2,c][i][m] & R_w[m][j]

    def aux(table, key, X, Y):
        if key not in table:
            P = [[[nv() for _ in rng] for _ in rng] for _ in rng]
            for i in rng:
                for m in rng:
                    for j in rng:
                        cl.append([-P[i][m][j], X[i][m]]); cl.append([-P[i][m][j], Y[m][j]])
            table[key] = P
        return table[key]

    for q in range(2):
        for a in occ:
            r = T[(q, a)]
            if r is None:
                continue
            w, dr, q2 = r
            if dr == 1:
                for b in occ:
                    P = aux(prodR, (w, q2, b), Lm[w], B[(q2, b)])
                    for i in rng:
                        for j in rng:
                            for k in rng:
                                cl.append([-B[(q, a)][i][k], -Rm[b][k][j]] + [P[i][m][j] for m in rng])
            else:
                for c in occ:
                    Q = aux(prodL, (c, q2, w), B[(q2, c)], Rm[w])
                    for i in rng:
                        for j in rng:
                            for k in rng:
                                cl.append([-Lm[c][i][k], -B[(q, a)][k][j]] + [Q[i][m][j] for m in rng])

    solver = Glucose4(bootstrap_with=cl)
    solver.conf_budget(conflicts)
    res = solver.solve_limited(expect_interrupt=False)
    out = {'d': d, 'shared': shared, 'det': det, 'vars': cnt[0], 'clauses': len(cl), 'secs': 0.0}
    if res is None:
        out['result'] = 'LIMIT'
    elif res is False:
        out['result'] = 'NO_AUTOMATON'
    else:
        model = set(x for x in solver.get_model() if x > 0)
        ident = [[1 if i == j else 0 for j in rng] for i in rng]   # filler for symbols that never occur
        bit = lambda v: 1 if v in model else 0
        mat = lambda M: [[bit(M[i][j]) for j in rng] for i in rng]
        cert = {'kind': 'far', 'd': d, 'shared': shared, 'det': det,
                'alpha': [bit(x) for x in al], 'beta': [bit(x) for x in be],
                'L': [mat(Lm[s]) if s in Lm else ident for s in range(6)],
                'R': [mat(Rm[s]) if s in Rm else ident for s in range(6)],
                'B': [[mat(B[(q, a)]) if a in occ else [[0] * d for _ in rng] for a in range(6)] for q in range(2)]}
        out['result'] = 'PROVED_NONHALT'; out['cert'] = cert
    solver.delete()
    out['secs'] = round(time.time() - t0, 3)
    return out


def main():
    import argparse, json
    ap = argparse.ArgumentParser()
    ap.add_argument('machine'); ap.add_argument('d', type=int)
    ap.add_argument('--shared', action='store_true'); ap.add_argument('--det', action='store_true')
    ap.add_argument('--conflicts', type=int, default=100_000)
    ap.add_argument('--cert')
    a = ap.parse_args()
    s = a.machine
    if s.isdigit(): s = tm.from_list(int(s))
    r = decide(tm.validate(s), a.d, a.shared, a.det, a.conflicts)
    cert = r.pop('cert', None)
    print(r)
    if cert:
        import far_check
        ok, msg, _ = far_check.check(s, cert)
        print('independent check:', ok, msg)
        if a.cert: json.dump(cert, open(a.cert, 'w'))


if __name__ == '__main__':
    main()
