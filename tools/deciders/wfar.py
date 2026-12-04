"""MITM-WFAR for k-symbol machines: search for a pair of deterministic weighted automata (integer weights) and an accept set of
(TM state, head symbol, left WA state, right WA state, interval of weight sums) that is forward closed; certificate checked by
wfar_check.py (shares no code with this file).  A failure proves nothing.

Credit and difference.  The method, the search strategy and the certificate idea are Iijil1's MITM-WFAR (https://github.com/Iijil1/MITMWFAR,
MIT licence; Zenodo 10.5281/zenodo.14914502), which is Go, hard-wired to nothing but takes standard-text-format machines of any alphabet.  This
file is a re-implementation (not a copy) with these deliberate differences:
  * only symbols that can occur on the tape (blank + everything a non-halting transition writes) are enumerated, so machines whose alphabet is
    only partly used get smaller automata and the checker does not have to cover impossible cells;
  * the accept-set derivation is a worklist with interval widening (a bound is dropped once the interval is wider than `maxw`, default 1000, like
    the original), re-clamped by the special sets; deterministic (FIFO order, successors sorted by tuple);
  * every certificate is re-checked by wfar_check.py (independent code) and, in the tests, by the original Go verifier;
  * a deterministic node budget (`nodes`) instead of wall-clock time: results are reproducible.

Search (as in the original).  Left and right WA start as {start state 0 (blank loops to itself, weight 0), dead state 1}.  Every transition
not yet chosen leads to the dead state.  Closure over (q, a, ls, rs) tuples ignoring weights (a MITM-DFA check; halting tuples are allowed
here) either closes or reaches the dead state through some transition (s, c); we branch: send that transition to a fresh state or to any
existing live state.  The search is iterative in the exact number of chosen transitions n = 2 .. nmax.  A closed pair with exactly n chosen
transitions gets weights: up to `wpairs` times, add +1 to one transition of the left WA and -1 to one of the right WA (and, after the first
pair, also -1 / +1); for each candidate (optionally with `mem` rounds of "memory": the states are replaced by the last transition used)
derive the accept set and let the checker decide.

backends: 'c' (wfar_search.c, compiled on first use with gcc into .cache/wfar/) or 'py' (this file, slow, the reference the C code is tested
against: the two visit exactly the same nodes in the same order); 'auto' = C if it can be built, else Python.
usage: python3 tools/deciders/wfar.py <machine string | id> [--n N] [--w PAIRS] [--mem M] [--nodes CAP] [--backend py|c] [--cert FILE]
"""
import os, re, sys, subprocess, hashlib, time
from collections import deque
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import tm
VERSION = 'wfar-1'
DEAD = 1
MAXW_DEFAULT = 1000


# ---------------------------------------------------------------- machine and automata
def validate(s):
    """Generic well-formedness check (any number of states and symbols <= 6; tm.validate is the 2-state 6-symbol special case)."""
    s = s.strip()
    rows = s.split('_')
    n = len(rows)
    if n < 1 or len(rows[0]) % 3 or not 1 <= len(rows[0]) // 3 <= 6 or n > 6:
        raise ValueError('malformed machine string: %r' % s)
    k = len(rows[0]) // 3
    pat = re.compile('^(?:[0-%d][LR][%s]|---)+$' % (k - 1, 'ABCDEF'[:n]))
    if not all(len(r) == 3 * k and pat.match(r) for r in rows):
        raise ValueError('malformed machine string: %r' % s)
    return s


def parse_machine(s):
    """Generic standard-text-format parser: returns (nstates, nsymbols, T) with T[(q,a)] = None or (write, +1 R / -1 L, next)."""
    rows = s.strip().split('_')
    n, k = len(rows), len(rows[0]) // 3
    T = {}
    for q, r in enumerate(rows):
        for a in range(k):
            c = r[3 * a:3 * a + 3]
            T[(q, a)] = None if c == '---' else (int(c[0]), 1 if c[1] == 'R' else -1, ord(c[2]) - 65)
    return n, k, T


def occurring(T):
    return sorted({0} | {r[0] for r in T.values() if r is not None})


class WA:
    __slots__ = ('n', 'nxt', 'wt')

    def __init__(self, n, nxt, wt):
        self.n, self.nxt, self.wt = n, nxt, wt

    def copy(self):
        return WA(self.n, [r[:] for r in self.nxt], [r[:] for r in self.wt])

    @staticmethod
    def initial(k):
        nxt = [[DEAD] * k for _ in range(2)]; wt = [[0] * k for _ in range(2)]
        nxt[0][0] = 0
        return WA(2, nxt, wt)

    def new_state(self, k):
        self.nxt.append([DEAD] * k); self.wt.append([0] * k); self.n += 1
        return self.n - 1

    def to_json(self):
        return {'delta': [[[self.nxt[s][a], self.wt[s][a]] for a in range(len(self.nxt[s]))] for s in range(self.n)]}


def succ(T, cfg, L, R, occ):
    """Successor tuples of an abstract configuration with the weight change, sorted by tuple (symbol outer, WA state inner)."""
    q, a, ls, rs = cfg
    t = T[(q, a)]
    if t is None:
        return []
    w, d, q2 = t
    res = []
    if d == -1:
        t2 = R.nxt[rs][w]; wr = R.wt[rs][w]
        for c in occ:
            for s in range(L.n):
                if L.nxt[s][c] == ls:
                    res.append(((q2, c, s, t2), wr - L.wt[s][c]))
    else:
        t2 = L.nxt[ls][w]; wl = L.wt[ls][w]
        for b in occ:
            for s in range(R.n):
                if R.nxt[s][b] == rs:
                    res.append(((q2, b, t2, s), wl - R.wt[s][b]))
    return res


def special_sets(W, occ):
    """(nonneg, nonpos): states that cannot be reached after a negative (positive) weight."""
    def closure(sign):
        seen = set(); todo = []
        for s in range(W.n):
            for a in occ:
                if W.wt[s][a] * sign > 0 and W.nxt[s][a] not in seen:
                    seen.add(W.nxt[s][a]); todo.append(W.nxt[s][a])
        while todo:
            s = todo.pop()
            for a in occ:
                t = W.nxt[s][a]
                if t not in seen:
                    seen.add(t); todo.append(t)
        return seen
    return set(range(W.n)) - closure(-1), set(range(W.n)) - closure(1)


def add_memory(W, occ, k):
    """Replace the states by the last transition used (original `addWFAMemory`): new state = transition (s, a) with a target that is alive;
    weights move to the next transition.  State 0 stays the blank loop, state 1 is the dead state."""
    num = {}; cur = 0
    for i in range(W.n):
        for j in occ:
            if W.nxt[i][j] != DEAD:
                num[(i, j)] = cur; cur += 1
                if i == 0 and j == 0:
                    cur += 1
    nxt = [[DEAD] * k for _ in range(cur)]; wt = [[0] * k for _ in range(cur)]
    for i in range(W.n):
        for j in occ:
            to = W.nxt[i][j]
            if to == DEAD:
                continue
            fr = num[(i, j)]
            for j2 in occ:
                if W.nxt[to][j2] != DEAD:
                    nxt[fr][j2] = num[(to, j2)]; wt[fr][j2] = W.wt[to][j2]
    return WA(cur, nxt, wt)


# ---------------------------------------------------------------- accept set
def derive_accept(T, L, R, occ, maxw=MAXW_DEFAULT):
    """Least-fixpoint style derivation with widening.  Returns {tuple: [lo, hi]} (None = unbounded) or None if a halting tuple is reached."""
    nnL, npL = special_sets(L, occ); nnR, npR = special_sets(R, occ)
    init = (0, 0, 0, 0)
    acc = {init: [0, 0]}
    work = deque([init]); inq = {init}
    while work:
        cur = work.popleft(); inq.discard(cur)
        lo, hi = acc[cur]
        nexts = succ(T, cur, L, R, occ)
        if not nexts and T[(cur[0], cur[1])] is None:
            return None
        for nt, D in nexts:
            l2 = None if lo is None else lo + D
            h2 = None if hi is None else hi + D
            hard_lo = nt[2] in nnL and nt[3] in nnR
            hard_hi = nt[2] in npL and nt[3] in npR
            if hard_lo and (l2 is None or l2 < 0):
                l2 = 0
            if hard_hi and (h2 is None or h2 > 0):
                h2 = 0
            if l2 is not None and h2 is not None and h2 < l2:
                continue
            if nt not in acc:
                acc[nt] = [l2, h2]
                if nt not in inq: work.append(nt); inq.add(nt)
                continue
            a = acc[nt]; change = False
            if a[0] is not None and (l2 is None or a[0] > l2):
                change = True
                if a[1] is None or l2 is None or a[1] - l2 > maxw:
                    a[0] = 0 if hard_lo else None
                else:
                    a[0] = l2
            if a[1] is not None and (h2 is None or a[1] < h2):
                change = True
                if a[0] is None or h2 is None or h2 - a[0] > maxw:
                    a[1] = 0 if hard_hi else None
                else:
                    a[1] = h2
            if change and nt not in inq:
                work.append(nt); inq.add(nt)
    return acc


def certificate(L, R, acc):
    return {'kind': 'wfar', 'L': L.to_json(), 'R': R.to_json(),
            'accept': [[q, a, ls, rs, b[0], b[1]] for (q, a, ls, rs), b in sorted(acc.items())]}


# ---------------------------------------------------------------- reference search (python)
class _Stop(Exception):
    pass


class _Search:
    def __init__(self, T, k, occ, wpairs, mem, maxw, nodes):
        self.T, self.k, self.occ, self.wpairs, self.mem, self.maxw, self.cap = T, k, occ, wpairs, mem, maxw, nodes
        self.nodes = 0; self.found = None

    def closure(self, L, R):
        T, occ = self.T, self.occ
        init = (0, 0, 0, 0)
        seen = {init}; todo = deque([init])
        while todo:
            cur = todo.popleft()
            t = T[(cur[0], cur[1])]
            for nt, _ in succ(T, cur, L, R, occ):
                if nt in seen:
                    continue
                if nt[2] == DEAD:
                    return (False, 'L', cur[2], t[0])
                if nt[3] == DEAD:
                    return (False, 'R', cur[3], t[0])
                seen.add(nt); todo.append(nt)
        return (True,)

    def rec(self, L, R, cur, target, maxL, maxR):
        self.nodes += 1
        if self.nodes > self.cap:
            raise _Stop()
        cl = self.closure(L, R)
        if cl[0]:
            if cur != target:
                return False
            return self.weights(L, R, 0)
        if cur >= target:
            return False
        _, side, bs, bsym = cl
        if side == 'L':
            if L.n < maxL:
                nl = L.copy(); ns = nl.new_state(self.k); nl.nxt[bs][bsym] = ns
                if self.rec(nl, R, cur + 1, target, maxL, maxR): return True
            for i in range(L.n):
                if i == DEAD: continue
                nl = L.copy(); nl.nxt[bs][bsym] = i
                if self.rec(nl, R, cur + 1, target, maxL, maxR): return True
        else:
            if R.n < maxR:
                nr = R.copy(); ns = nr.new_state(self.k); nr.nxt[bs][bsym] = ns
                if self.rec(L, nr, cur + 1, target, maxL, maxR): return True
            for i in range(R.n):
                if i == DEAD: continue
                nr = R.copy(); nr.nxt[bs][bsym] = i
                if self.rec(L, nr, cur + 1, target, maxL, maxR): return True
        return False

    def weights(self, L, R, npairs):
        tl, tr = L, R
        for _ in range(self.mem):
            tl = add_memory(tl, self.occ, self.k); tr = add_memory(tr, self.occ, self.k)
        acc = derive_accept(self.T, tl, tr, self.occ, self.maxw)
        if acc:
            self.found = (tl, tr, acc, L, R)
            return True
        if npairs >= self.wpairs:
            return False
        perms = [(1, -1)] + ([(-1, 1)] if npairs > 0 else [])
        for wl, wr in perms:
            for ls in range(L.n):
                for lc in range(self.k):
                    if L.nxt[ls][lc] == DEAD or (ls == 0 and lc == 0): continue
                    nl = L.copy(); nl.wt[ls][lc] += wl
                    for rsn in range(R.n):
                        for rc in range(self.k):
                            if R.nxt[rsn][rc] == DEAD or (rsn == 0 and rc == 0): continue
                            nr = R.copy(); nr.wt[rsn][rc] += wr
                            if self.weights(nl, nr, npairs + 1): return True
        return False


def search_py(string, n=8, maxL=None, maxR=None, wpairs=1, mem=0, nodes=2_000_000, maxw=MAXW_DEFAULT, nmin=2):
    nq, k, T = parse_machine(string)
    occ = occurring(T)
    S = _Search(T, k, occ, wpairs, mem, maxw, nodes)
    out = {'backend': 'py'}
    try:
        for target in range(nmin, n + 1):
            L = WA.initial(k); R = WA.initial(k)
            if S.rec(L, R, 2, target, maxL or n, maxR or n):
                tl, tr, acc, L0, R0 = S.found
                out.update(result='FOUND', transitions=target, nodes=S.nodes, cert=certificate(tl, tr, acc))
                return out
        out.update(result='EXHAUSTED', nodes=S.nodes)
    except _Stop:
        out.update(result='LIMIT', nodes=S.nodes)
    return out


# ---------------------------------------------------------------- C backend
_BIN = {}


def _build():
    src = os.path.join(HERE, 'wfar_search.c')
    h = hashlib.sha256(open(src, 'rb').read()).hexdigest()[:12]
    d = os.path.join(tm.ROOT, '.cache', 'wfar'); os.makedirs(d, exist_ok=True)
    exe = os.path.join(d, 'wfar_search_' + h)
    if not os.path.exists(exe):
        r = subprocess.run(['gcc', '-O2', '-o', exe + '.tmp', src], capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError('gcc failed: ' + r.stderr[:500])
        os.replace(exe + '.tmp', exe)
    return exe


def available():
    try:
        _BIN.setdefault('exe', _build()); return True, ''
    except Exception as e:
        return False, 'C backend unavailable (%s); the Python backend still works' % (e,)


def search_c(string, n=8, maxL=None, maxR=None, wpairs=1, mem=0, nodes=50_000_000, maxw=MAXW_DEFAULT, nmin=2, secs=600.0):
    exe = _BIN.setdefault('exe', _build())
    args = [exe, string, str(n), str(maxL or n), str(maxR or n), str(wpairs), str(mem), str(nodes), str(maxw), str(nmin)]
    try:
        r = subprocess.run(args, capture_output=True, text=True, timeout=secs)
    except subprocess.TimeoutExpired:
        return {'backend': 'c', 'result': 'TIMEOUT', 'nodes': None}
    lines = r.stdout.split('\n')
    head = lines[0].split()
    out = {'backend': 'c', 'result': head[0], 'nodes': int(head[1]) if len(head) > 1 else None}
    if head[0] == 'FOUND':
        target, nL, nR = int(head[2]), int(head[3]), int(head[4])
        nq, k, T = parse_machine(string)
        def rd(line, cnt):
            v = list(map(int, line.split())); W = WA(cnt, [], [])
            for s in range(cnt):
                W.nxt.append([v[2 * (s * k + a)] for a in range(k)]); W.wt.append([v[2 * (s * k + a) + 1] for a in range(k)])
            return W
        L = rd(lines[1], nL); R = rd(lines[2], nR)
        occ = occurring(T)
        tl, tr = L, R
        for _ in range(mem):
            tl = add_memory(tl, occ, k); tr = add_memory(tr, occ, k)
        acc = derive_accept(T, tl, tr, occ, maxw)
        if not acc:
            out['result'] = 'ERROR'; out['reason'] = 'C candidate does not reproduce an accept set in Python'
        else:
            out['transitions'] = target; out['cert'] = certificate(tl, tr, acc)
    elif head[0] not in ('EXHAUSTED', 'LIMIT'):
        out['result'] = 'ERROR'; out['reason'] = (r.stderr or r.stdout)[:300]
    return out


def decide(string, n=8, wpairs=1, mem=0, nodes=None, maxL=None, maxR=None, maxw=MAXW_DEFAULT, backend='auto', secs=600.0, nmin=2):
    """Return dict(result, ...).  result: PROVED_NONHALT | INCONCLUSIVE (every automaton pair within the bounds tried) | LIMIT (node budget)."""
    t0 = time.time()
    validate(string)
    use_c = backend == 'c' or (backend == 'auto' and available()[0])
    if use_c:
        r = search_c(string, n, maxL, maxR, wpairs, mem, nodes or 50_000_000, maxw, nmin, secs)
    else:
        r = search_py(string, n, maxL, maxR, wpairs, mem, nodes or 2_000_000, maxw, nmin)
    out = {'n': n, 'wpairs': wpairs, 'mem': mem, 'backend': r['backend'], 'nodes': r.get('nodes'), 'secs': round(time.time() - t0, 3)}
    res = r['result']
    if res == 'FOUND':
        out['result'] = 'PROVED_NONHALT'; out['cert'] = r['cert']; out['transitions'] = r['transitions']
    elif res == 'EXHAUSTED':
        out['result'] = 'INCONCLUSIVE'
    elif res in ('LIMIT', 'TIMEOUT'):
        out['result'] = 'LIMIT' if res == 'LIMIT' else 'TIMEOUT'
    else:
        out['result'] = 'ERROR'; out['reason'] = r.get('reason', res)
    return out


def main():
    import argparse, json
    ap = argparse.ArgumentParser()
    ap.add_argument('machine'); ap.add_argument('--n', type=int, default=8); ap.add_argument('--w', type=int, default=1)
    ap.add_argument('--mem', type=int, default=0); ap.add_argument('--nodes', type=int); ap.add_argument('--backend', default='auto')
    ap.add_argument('--cert')
    a = ap.parse_args()
    s = a.machine
    if s.isdigit(): s = tm.from_list(int(s))
    r = decide(validate(s), a.n, a.w, a.mem, a.nodes, backend=a.backend)
    cert = r.pop('cert', None)
    print(r)
    if cert:
        import wfar_check
        ok, msg, _ = wfar_check.check(s, cert)
        print('independent check:', ok, msg)
        if a.cert: json.dump(cert, open(a.cert, 'w'))


if __name__ == '__main__':
    main()
