"""Independent checker for tagged block-DFA certificates (kind 'blockdfa_tag').  Shares no code with sweeps/bdfa_sweep/bdfa.cpp.

Claim when check() accepts: from the blank tape in state A the machine never reads a halting transition.

A tagged block-DFA certificate is a block-DFA certificate (blockdfa_check.py) for the *decorated* machine.  Every block on the tape carries a tag, 0 on the initial
blank tape.  When a block step entered in macro state qs on a block of content c and tag t leaves the block, the block it writes gets tag f(mode, qs, c, t).
cert['mirror'] = True means the certificate is for the left-right mirror image of the machine.
Deleting the tags from a run of the decorated machine gives the run of the real machine (f never influences the machine), so non-halting of the decorated machine
implies non-halting of the real one, for ANY function f.  Symbol i of the automata is the pair (blocks[i], tags[i]); symbol 0 = (blank, 0).  The closure argument is
the one in blockdfa_check.py with this symbol alphabet: tabulated edges EL/ER, start tuple (0,0,0,0), every successor of every listed tuple listed, no halting step.
f is computed here from `mode`; nothing about it is read from the certificate.
"""
from blockdfa_check import parse_machine, run_block

VERSION = 'blockdfa_tag_check-1'
CELL_MODES = (4,)


def tag_of(mode, qs, cells, t):
    if mode == 0: return 0                   # untagged: plain block-DFA closure
    w = qs + 1                               # writer: 1..8
    if mode == 1: return w
    if mode == 2: return w + 9 * (t % 9)
    if mode == 3: return w + 9 * (t % 81)
    if mode == 4: return w + 9 * cells[0]
    if mode == 5: return w + 9 * ((t // 9 + 1) % 2)
    if mode == 6: return w + 9 * ((t // 9 + 1) % 3)
    if mode == 7: return w + 9 * min(t // 9 + 1, 3)
    if mode == 8: return t if t else w
    if mode == 9: return (t % 9 if t else w) + 9 * w
    if 10 <= mode <= 17: return w + 9 * ((t // 9 + 1) % (mode - 6))          # visits mod 4..11
    if 20 <= mode <= 25: return w + 9 * min(t // 9 + 1, mode - 16)          # visits capped 4..9
    if 30 <= mode <= 33: return w + 9 * (t % 9) + 81 * ((t // 81 + 1) % (mode - 28))   # two writers + visits mod 2..5
    if 40 <= mode <= 43: return (w + 1) // 2 + 9 * ((t // 9 + 1) % (mode - 38))        # machine state only + visits mod 2..5
    if 50 <= mode <= 53: return 1 + 9 * ((t // 9 + 1) % (mode - 48))                   # visits mod 2..5 only
    if 60 <= mode <= 63: return w + 9 * (t % 81) + 729 * ((t // 729 + 1) % (mode - 58))       # three writers + visits mod 2..5
    if 64 <= mode <= 67: return w + 9 * (t % 9) + 81 * ((t // 81 + 1) % (mode - 58))           # two writers + visits mod 6..9
    if mode == 70: return w + 9 * cells[0] + 54 * (t % 54)                                    # last two (writer, replaced cell)
    if 71 <= mode <= 73: return w + 9 * cells[0] + 54 * ((t // 54 + 1) % (mode - 69))          # (writer, replaced cell) + visits mod 2..4
    if 80 <= mode <= 87:                                                                      # two writers + visits: exact to c, then mod m
        c, m, v = 2 + (mode - 80) // 4 * 2, 2 + (mode - 80) % 4, t // 81
        v = v + 1 if v < c else c + (v + 1 - c) % m
        return w + 9 * (t % 9) + 81 * v
    if mode == 90: return w + 9 * (t % 729)                                                   # last four writers
    if mode == 91: return w + 9 * (t % 6561)                                                  # last five writers
    raise ValueError('unknown tag mode')


def check(string, cert, max_tuples=3_000_000):
    """Return (ok, message, stats)."""
    try:
        if not isinstance(cert, dict) or cert.get('kind') != 'blockdfa_tag':
            return False, 'unknown certificate kind', {}
        nq, nk, T = parse_machine(string)
        b, mode = cert['b'], cert['tag']
        mirror = cert.get('mirror', False)
        if not isinstance(mirror, bool):
            return False, 'bad mirror flag', {}
        if mirror:                           # M halts from blank tape iff its left-right mirror image does
            T = {k: (None if v is None else (v[0], -v[1], v[2])) for k, v in T.items()}
        if not (isinstance(b, int) and 1 <= b <= 4096 and isinstance(mode, int)):
            return False, 'bad block size or tag mode', {}
        syms = list(zip((tuple(x) for x in cert['blocks']), cert['tags']))
        if len(cert['blocks']) != len(cert['tags']) or not syms or syms[0] != ((0,) * b, 0) or len(set(syms)) != len(syms):
            return False, 'symbol table must start with the untagged blank and have no duplicates', {}
        if any(len(c) != b or any(not isinstance(v, int) or not 0 <= v < nk for v in c) or not isinstance(t, int) for c, t in syms):
            return False, 'malformed symbol', {}
        N = len(syms); idx = {s: i for i, s in enumerate(syms)}
        S = cert['states']
        if not (isinstance(S, int) and 1 <= S <= 50_000_000):
            return False, 'bad number of states', {}
        tabs = []
        for key in ('edgesL', 'edgesR'):
            E = {}
            for p, c, q in cert[key]:
                if not (0 <= p < S and 0 <= q < S and 0 <= c < N) or E.setdefault((p, c), q) != q:
                    return False, 'malformed or non-functional edge in %s' % key, {}
            if E.get((0, 0)) != 0:
                return False, '%s: blank loop missing' % key, {}
            pre = {}
            for (p, c), q in E.items():
                pre.setdefault(q, []).append((c, p))
            tabs.append((E, pre))
        (EL, preL), (ER, preR) = tabs
        tuples = set()
        for qs, a, x, r in cert['tuples']:
            if not (0 <= qs < 2 * nq and 0 <= a < N and 0 <= x < S and 0 <= r < S):
                return False, 'malformed tuple', {}
            tuples.add((qs, a, x, r))
        if len(tuples) > max_tuples or (0, 0, 0, 0) not in tuples:
            return False, 'too many tuples or start tuple missing', {}
        cache = {}
        for qs, a, x, r in tuples:
            if (qs, a) not in cache:
                cache[(qs, a)] = run_block(T, b, qs, syms[a][0])
            res = cache[(qs, a)]
            if res[0] in ('halt', 'timeout'):
                return False, 'a listed tuple halts or exceeds the step cap', {}
            if res[0] == 'loop':
                continue
            _, cells, d, qs2 = res
            key = (cells, tag_of(mode, qs, syms[a][0], syms[a][1]))
            if key not in idx:
                return False, 'symbol table not closed', {}
            w = idx[key]
            if d == 1:
                x2 = EL.get((x, w))
                if x2 is None or any((qs2, c, x2, r2) not in tuples for c, r2 in preR.get(r, ())):
                    return False, 'right move not closed', {}
            else:
                r2 = ER.get((r, w))
                if r2 is None or any((qs2, c, x2, r2) not in tuples for c, x2 in preL.get(x, ())):
                    return False, 'left move not closed', {}
        return True, 'closed: %d tuples, %d states, %d symbols, b=%d, tag %d' % (len(tuples), S, N, b, mode), {'tuples': len(tuples), 'states': S}
    except (KeyError, ValueError, TypeError, IndexError) as e:
        return False, 'malformed certificate: %s' % (e,), {}
