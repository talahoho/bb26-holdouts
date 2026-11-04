"""Independent checker for MITM-WFAR certificates (kind 'wfar').  Shares no code with wfar.py (it parses the machine string itself).

Method: Iijil1's Meet-in-the-Middle Weighted Finite Automata Reduction (https://github.com/Iijil1/MITMWFAR, MIT), generalised here to
any alphabet.  A certificate is two deterministic weighted automata (WA) and an accept set; it proves that the machine, started
on the blank tape in state A, never reads a halting transition.  A failure to find or check a certificate proves nothing.

Certificate (JSON):  {'kind': 'wfar', 'L': WA, 'R': WA, 'accept': [[q, a, ls, rs, lo, hi], ...]}
  WA = {'delta': [[[next, weight] for each symbol 0..k-1] for each state]}; state 0 is the start state.  Weights are Python integers.
  accept tuples: TM state q, head symbol a, left WA state ls, right WA state rs, weight-sum bounds lo <= W <= hi (null = unbounded).

Definitions.  A configuration is (q, u, a, v): u the tape left of the head, v the tape right of the head, both followed (preceded)
by infinitely many blanks.  The left WA reads u from its far end towards the head, the right WA reads v from its far end towards the
head; ls, rs are the states reached and wL(u), wR(v) the sums of the transition weights on the way.  W = wL(u) + wR(v).
Leading-blank invariant: delta[0][0] = (0, 0) in both WA, so the infinite blank background is read without changing state or
weight and (ls, rs, W) are well defined.

Proof obligations checked here (all finite):
 (1) leading-blank invariants;
 (2) start: tuple (A, 0, 0, 0) is accepted and 0 lies in its interval;
 (3) no accepted tuple has a halting (q, a);
 (4) forward closure.  Take an accepted tuple t = (q, a, ls, rs, lo, hi) with transition (q, a) -> (w, d, q2).
     d = L: the left tape is u' c, so (s, c) is any WA-left transition with delta_L[s][c] = ls; the new configuration has head
        symbol c, left state s, right state delta_R[rs][w] and W' = W - wt_L(s, c) + wt_R(rs, w).
     d = R: the right tape is b v', so (s, b) is any WA-right transition with delta_R[s][b] = rs; the new configuration has head
        symbol b, right state s, left state delta_L[ls][w] and W' = W + wt_L(ls, w) - wt_R(s, b).
     Then [lo + D, hi + D], cut down by the SPECIAL SETS (below), must be empty or contained in the interval of the accepted tuple of
     the new configuration, which must exist.
 Special sets, derived here from the automata (maximal sets, so the claim is as strong as possible): a WA state is non-negative if
 it is not reachable from the target of a negative-weight transition (so every path from the start into it has only weights >= 0
 and wX(word) >= 0), non-positive symmetrically.  If both ls and rs are non-negative then W >= 0; if both are non-positive then W <= 0.
 Only symbols that can occur on the tape (the blank and every symbol written by a non-halting transition) are used for the closure,
 for the special sets and for the predecessor enumeration: real words contain no other symbols.
Induction: the start configuration is covered by (2); by (4) every successor of a covered configuration is covered; by (3) a
covered configuration does not read a halting transition.  Hence the machine never halts.
"""
VERSION = 'wfar_check-1'


def parse_machine(s):
    """Standard text format 'XXXXXX_YYYYYY...': per state, 3 characters per symbol: write digit, L/R, next-state letter, or '---'."""
    rows = s.strip().split('_')
    if len(rows) < 1 or any(len(r) != len(rows[0]) or len(r) % 3 for r in rows) or not rows[0]:
        raise ValueError('malformed machine string')
    n, k = len(rows), len(rows[0]) // 3
    T = {}
    for q, r in enumerate(rows):
        for a in range(k):
            c = r[3 * a:3 * a + 3]
            if c == '---':
                T[(q, a)] = None
                continue
            if not (c[0].isdigit() and int(c[0]) < k and c[1] in 'LR' and 'A' <= c[2] < chr(ord('A') + n)):
                raise ValueError('malformed transition %r' % c)
            T[(q, a)] = (int(c[0]), 1 if c[1] == 'R' else -1, ord(c[2]) - 65)
    return n, k, T


def _int(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _wa(w, k, what):
    """Validate a WA, return (delta) as list of lists of (next, weight)."""
    if not isinstance(w, dict) or not isinstance(w.get('delta'), list) or not w['delta']:
        raise ValueError('%s: missing delta' % what)
    d = w['delta']; n = len(d)
    out = []
    for row in d:
        if not isinstance(row, list) or len(row) != k:
            raise ValueError('%s: every state needs one transition per symbol (%d)' % (what, k))
        r = []
        for e in row:
            if not (isinstance(e, (list, tuple)) and len(e) == 2 and _int(e[0]) and _int(e[1]) and 0 <= e[0] < n):
                raise ValueError('%s: malformed transition %r' % (what, e))
            r.append((e[0], e[1]))
        out.append(r)
    return out


def _special(delta, occ):
    """(nonneg, nonpos) state sets from the automaton alone (occurring symbols only)."""
    n = len(delta)
    def closure(sign):
        seen = set()
        todo = []
        for s in range(n):
            for a in occ:
                t, w = delta[s][a]
                if w * sign > 0 and t not in seen:
                    seen.add(t); todo.append(t)
        while todo:
            s = todo.pop()
            for a in occ:
                t = delta[s][a][0]
                if t not in seen:
                    seen.add(t); todo.append(t)
        return seen
    neg, pos = closure(-1), closure(1)
    return set(range(n)) - neg, set(range(n)) - pos


def check(string, cert):
    """Return (ok, message, stats)."""
    try:
        if not isinstance(cert, dict) or cert.get('kind') != 'wfar':
            return False, 'unknown certificate kind', {}
        nq, k, T = parse_machine(string)
        dL = _wa(cert['L'], k, 'left WA'); dR = _wa(cert['R'], k, 'right WA')
        occ = sorted({0} | {r[0] for r in T.values() if r is not None})
        if dL[0][0] != (0, 0) or dR[0][0] != (0, 0):
            return False, 'leading-blank invariant violated: delta[0][0] must be (0, 0)', {}
        nnL, npL = _special(dL, occ)
        nnR, npR = _special(dR, occ)
        acc = {}
        for e in cert['accept']:
            if not (isinstance(e, (list, tuple)) and len(e) == 6):
                return False, 'malformed accept entry %r' % (e,), {}
            q, a, ls, rs, lo, hi = e
            if not (_int(q) and _int(a) and _int(ls) and _int(rs) and 0 <= q < nq and 0 <= a < k and 0 <= ls < len(dL) and 0 <= rs < len(dR)):
                return False, 'accept entry out of range %r' % (e,), {}
            if not ((lo is None or _int(lo)) and (hi is None or _int(hi))):
                return False, 'bounds must be integers or null: %r' % (e,), {}
            if lo is not None and hi is not None and lo > hi:
                return False, 'empty interval in accept entry %r' % (e,), {}
            if (q, a, ls, rs) in acc:
                return False, 'duplicate accept tuple %r' % ((q, a, ls, rs),), {}
            acc[(q, a, ls, rs)] = (lo, hi)
        st = (0, 0, 0, 0)
        if st not in acc:
            return False, 'the start tuple (A, 0, 0, 0) is not accepted', {}
        lo, hi = acc[st]
        if (lo is not None and lo > 0) or (hi is not None and hi < 0):
            return False, 'the start weight 0 is outside the accepted interval', {}
        for (q, a, ls, rs) in acc:
            if T[(q, a)] is None:
                return False, 'a halting configuration (%s,%d) is accepted' % (chr(65 + q), a), {}
        nsucc = 0
        for (q, a, ls, rs), (lo, hi) in sorted(acc.items()):
            w, dr, q2 = T[(q, a)]
            succ = []
            if dr == -1:
                for s in range(len(dL)):
                    for c in occ:
                        if dL[s][c][0] == ls:
                            t, wr = dR[rs][w]
                            succ.append(((q2, c, s, t), wr - dL[s][c][1]))
            else:
                for s in range(len(dR)):
                    for b in occ:
                        if dR[s][b][0] == rs:
                            t, wl = dL[ls][w]
                            succ.append(((q2, b, t, s), wl - dR[s][b][1]))
            for (nt, D) in succ:
                nsucc += 1
                l2 = None if lo is None else lo + D
                h2 = None if hi is None else hi + D
                if nt[2] in nnL and nt[3] in nnR and (l2 is None or l2 < 0):
                    l2 = 0
                if nt[2] in npL and nt[3] in npR and (h2 is None or h2 > 0):
                    h2 = 0
                if l2 is not None and h2 is not None and h2 < l2:
                    continue            # no real configuration has this tuple and weight
                if nt not in acc:
                    return False, 'closure fails: tuple %s is reachable from %s but not accepted' % (nt, (q, a, ls, rs)), {}
                al, ah = acc[nt]
                if al is not None and (l2 is None or al > l2):
                    return False, 'closure fails: lower bound of %s too high (%s > %s) from %s' % (nt, al, l2, (q, a, ls, rs)), {}
                if ah is not None and (h2 is None or ah < h2):
                    return False, 'closure fails: upper bound of %s too low (%s < %s) from %s' % (nt, ah, h2, (q, a, ls, rs)), {}
        nw = sum(1 for dd in (dL, dR) for row in dd for (_, w) in row if w)
        return True, 'closed: left %d / right %d WA states, %d accepted tuples, %d successor checks, %d non-zero weights' % (len(dL), len(dR), len(acc), nsucc, nw), \
            {'left_states': len(dL), 'right_states': len(dR), 'tuples': len(acc), 'weights': nw}
    except (KeyError, ValueError, TypeError, IndexError) as e:
        return False, 'malformed certificate: %s' % (e,), {}
