"""Shared helpers: parse and validate machine strings, reference simulator, canonical form, list access.

A machine string is 'XXXXXX_YYYYYY' where each X is 'wDs' (write w in 0..5, move D in L/R, next state s in A/B)
or '---' for the halting transition.  Start: state A, blank tape, head at cell 0.
"""
import re, os, sys, json, hashlib, gzip

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST = os.path.join(ROOT, 'data', 'holdouts_389503.txt.gz')
_T = r'(?:[0-5][LR][AB]|---)'
_PAT = re.compile('^' + _T * 6 + '_' + _T * 6 + '$')
FNV_OFF = 1469598103934665603
FNV_PRIME = 1099511628211
M64 = (1 << 64) - 1


def validate(s):
    """Return the string stripped if it is a well-formed machine string, else raise ValueError."""
    s = s.strip()
    if not _PAT.match(s):
        raise ValueError('malformed machine string: %r' % s)
    return s


def parse(s):
    """Return T[(state, symbol)] = None (halt) or (write, dir(+1 R / -1 L), next_state)."""
    s = validate(s)
    T = {}
    for st, row in enumerate(s.split('_')):
        for v in range(6):
            c = row[3 * v:3 * v + 3]
            T[(st, v)] = None if c == '---' else (int(c[0]), 1 if c[1] == 'R' else -1, 'AB'.index(c[2]))
    return T


def read_list():
    with gzip.open(LIST, 'rt') as f:
        return [validate(x) for x in f.read().split('\n') if x.strip()]


_LIST_CACHE = []


def from_list(mid):
    """Machine id (= 1-based line number in the holdout list) -> machine string."""
    if not _LIST_CACHE:
        _LIST_CACHE.extend(read_list())
    k = int(mid)
    if not 1 <= k <= len(_LIST_CACHE):
        raise KeyError('id %s is not in the list (%d lines)' % (mid, len(_LIST_CACHE)))
    return _LIST_CACHE[k - 1]


def run_ref(s, checks, stop_on_halt=True):
    """Reference simulator (Python, slow).  checks: sorted list of step counts at which to report
    (state, head, mn, mx, nonzero, tape hash).  Returns (reports dict, halt or None, final).
    Step count = number of transitions executed; halt is reported when the halting cell is next."""
    T = parse(s)
    tape = {}
    pos = 0; st = 0; mn = mx = 0; nz = 0
    reports = {}
    checks = sorted(set(checks))
    ci = 0
    last = checks[-1] if checks else 0
    t = 0
    halt = None

    def snap():
        h = FNV_OFF
        for i in range(mn, mx + 1):
            h = ((h ^ tape.get(i, 0)) * FNV_PRIME) & M64
        return {'state': 'AB'[st], 'head': pos, 'mn': mn, 'mx': mx, 'nz': nz, 'hash': '%016x' % h}

    while True:
        while ci < len(checks) and checks[ci] == t:
            reports[t] = snap(); ci += 1
        if t >= last:
            break
        v = tape.get(pos, 0)
        r = T[(st, v)]
        if r is None:
            halt = {'steps': t, 'state': 'AB'[st], 'symbol': v, 'head': pos, 'mn': mn, 'mx': mx, 'nz': nz}
            break
        w, d, ns = r
        tape[pos] = w
        nz += (w != 0) - (v != 0)
        pos += d; st = ns; t += 1
        if pos < mn: mn = pos
        elif pos > mx: mx = pos
    return reports, halt


def used_cells_key(s, steps=5000):
    """Behavioural canonical form: simulate, relabel symbols by first appearance, order transitions by
    first use, take the lexicographic minimum over the left/right mirror image.  Returns (key, stable)
    where stable means no new transition was first used in the last half of the run."""
    T = parse(s)
    tape = {}; pos = 0; st = 0
    symmap = {0: 0}
    order = []          # first-use order of (state, read)
    seen = set()
    last_new = 0
    for t in range(steps):
        v = tape.get(pos, 0)
        if (st, v) not in seen:
            seen.add((st, v)); order.append((st, v)); last_new = t
        r = T[(st, v)]
        if r is None:
            break
        w, d, ns = r
        for x in (v, w):
            if x not in symmap:
                symmap[x] = len(symmap)
        tape[pos] = w; pos += d; st = ns
    stable = last_new < steps // 2
    outs = []
    for mirror in (False, True):
        parts = []
        for (s0, v) in order:
            r = T[(s0, v)]
            if r is None:
                parts.append('%s%d:H' % ('AB'[s0], symmap[v]))
            else:
                w, d, ns = r
                if mirror: d = -d
                parts.append('%s%d:%d%s%s' % ('AB'[s0], symmap[v], symmap[w], 'R' if d > 0 else 'L', 'AB'[ns]))
        outs.append(' '.join(parts))
    return min(outs), stable


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()[:16]
