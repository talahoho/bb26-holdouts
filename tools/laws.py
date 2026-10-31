"""Exact laws for edge-extension times.

Input: T[m-1] = step at which the edge first reached distance m from the start cell (m = 1, 2, ...).
  quasi_poly(T)   -> smallest (degree, period) such that the stride-p difference of order degree+1 vanishes on a
                     tail of the sequence; returns the fitted polynomials per residue class (exact rationals) and
                     the first index from which the law holds.
  recurrence(T)   -> shortest linear recurrence over GF(2^61-1) (Berlekamp-Massey) with verification count.
  power_fit(T)    -> T ~ c * m^alpha from the last half of the events.
All results are descriptions of recorded events; they are Empirical until proved.
"""
import math
from fractions import Fraction
from math import comb

P61 = (1 << 61) - 1


def _delta(T, n, p, k):
    return sum((-1) ** (k - j) * comb(k, j) * T[n + j * p] for j in range(k + 1))


def quasi_poly(T, maxp=300, maxdeg=4, tail=3000, min_tests=30):
    N = len(T)
    if N < 2 * min_tests:
        return {'found': False, 'reason': 'only %d events' % N}
    # search window: the newest half of the events (at most `tail`), so an initial transient does not hide a law
    lo0 = N - min(tail, max(2 * min_tests, N // 2))
    for d in range(0, maxdeg + 1):
        k = d + 1
        for p in range(1, maxp + 1):
            span = k * p
            ntests = N - span - lo0
            if ntests < min_tests:
                break
            ok = True
            # check the tail window, newest first (fail fast)
            for n in range(N - span - 1, lo0 - 1, -1):
                if _delta(T, n, p, k) != 0:
                    ok = False; break
            if not ok:
                continue
            # extend backwards over everything: n0 = first index from which the law holds
            n0 = lo0
            while n0 > 0 and _delta(T, n0 - 1, p, k) == 0:
                n0 -= 1
            tests = N - span - n0
            if tests < min_tests:
                continue
            polys = _fit(T, n0, p, d)
            if polys is None:
                continue
            return {'found': True, 'degree': d, 'period': p, 'from_m': n0 + 1, 'events': N,
                    'tests': tests, 'polys': [[str(c) for c in co] for co in polys] if polys else None,
                    'formula': _fmt(polys, p)}
    return {'found': False, 'reason': 'no quasi-polynomial law with period <= %d and degree <= %d on the last %d events' % (maxp, maxdeg, min(N, tail)), 'events': N}


def _solve(points, d):
    """Exact polynomial of degree d through d+1 points [(x, y)], coefficient list a0..ad (Fractions)."""
    n = d + 1
    A = [[Fraction(x) ** j for j in range(n)] + [Fraction(y)] for x, y in points[:n]]
    for c in range(n):
        piv = next(r for r in range(c, n) if A[r][c] != 0)
        A[c], A[piv] = A[piv], A[c]
        inv = 1 / A[c][c]
        A[c] = [v * inv for v in A[c]]
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = A[r][c]
                A[r] = [a - f * b for a, b in zip(A[r], A[c])]
    return [A[i][n] for i in range(n)]


def _fit(T, n0, p, d):
    polys = []
    N = len(T)
    for c in range(p):
        idx = [i for i in range(n0, N) if (i + 1) % p == c % p]
        pts = [(i + 1, T[i]) for i in idx]
        co = _solve(pts, d)
        bad = [x for x, y in pts if sum(co[j] * Fraction(x) ** j for j in range(d + 1)) != y]
        if bad:
            return None
        polys.append(co)
    return polys


def _fmt_poly(co):
    out = ''
    for j in range(len(co) - 1, -1, -1):
        c = co[j]
        if c == 0:
            continue
        mag = abs(c)
        ms = str(mag) if mag.denominator == 1 else '(%s)' % mag
        if j > 0 and mag == 1:
            ms = ''
        body = ms + ('' if j == 0 else ('m' if j == 1 else 'm^%d' % j))
        if not out:
            out = ('-' if c < 0 else '') + body
        else:
            out += (' - ' if c < 0 else ' + ') + body
    return out or '0'


def _fmt(polys, p):
    if polys is None: return None
    if p == 1: return 'T(m) = ' + _fmt_poly(polys[0])
    return {'m mod %d = %d' % (p, c): 'T(m) = ' + _fmt_poly(polys[c]) for c in range(min(p, 12))} if p <= 12 else '%d residue classes' % p


def bm(seq, p=P61):
    """Berlekamp-Massey over GF(p).  Returns the connection polynomial C (C[0]=1) and the length L."""
    C = [1]; B = [1]; L = 0; m = 1; b = 1
    for n, s in enumerate(seq):
        d = s % p
        for i in range(1, L + 1):
            d = (d + C[i] * seq[n - i]) % p
        if d == 0:
            m += 1
        elif 2 * L <= n:
            Tm = C[:]
            coef = d * pow(b, p - 2, p) % p
            C = C + [0] * (len(B) + m - len(C))
            for i, bi in enumerate(B):
                C[i + m] = (C[i + m] - coef * bi) % p
            L = n + 1 - L; B = Tm; b = d; m = 1
        else:
            coef = d * pow(b, p - 2, p) % p
            C = C + [0] * (len(B) + m - len(C))
            for i, bi in enumerate(B):
                C[i + m] = (C[i + m] - coef * bi) % p
            m += 1
    return C[:L + 1] + [0] * (L + 1 - len(C)), L


def recurrence(T, K=120, spare_needed=2):
    """Shortest linear recurrence found on the first K events, verified on all events (mod 2^61-1)."""
    N = len(T)
    if N < 8:
        return {'found': False, 'reason': 'only %d events' % N}
    K = min(K, N)
    C, L = bm(T[:K])
    if 2 * L > K - spare_needed:
        return {'found': False, 'reason': 'no recurrence of order <= %d on the first %d events' % ((K - spare_needed) // 2, K)}
    ok = all((sum(C[i] * T[n - i] for i in range(L + 1))) % P61 == 0 for n in range(L, N))
    if not ok:
        return {'found': False, 'reason': 'candidate of order %d fails on later events' % L}
    return {'found': True, 'order': L, 'fit_events': K, 'verified_beyond_fit': N - K + (K - 2 * L),
            'coeffs_mod_p': C, 'weak': (K - 2 * L) + (N - K) < 6}


def power_fit(T):
    """T ~ c m^alpha on the last 3/4 of the events (only meaningful with >= 100 events), and the last ratios."""
    N = len(T)
    ratios = [round(T[i + 1] / T[i], 4) for i in range(max(0, N - 4), N - 1) if T[i]]
    out = {'events': N, 'last_ratios': ratios}
    if N >= 100:
        a, b = N // 4, N - 1
        alpha = math.log(T[b] / T[a]) / math.log((b + 1) / (a + 1))
        out['alpha'] = alpha
        out['c'] = T[b] / (b + 1) ** alpha
    return out


def analyse(T):
    """Everything for one edge; T may be empty."""
    if not T:
        return {'events': 0}
    out = {'events': len(T), 'first': T[:6], 'last_step': T[-1]}
    out['power'] = power_fit(T)
    out['quasi_poly'] = quasi_poly(T)
    out['recurrence'] = recurrence(T)
    return out
