"""Independent checker for block-DFA certificates with a head register (kind 'blockdfa_reg').  Shares no code with sweeps/bdfa2_sweep/bdfa2.cpp.

Claim when check() accepts: from the blank tape in state A the machine never reads a halting transition.

Same closure argument as blockdfa_tag_check.py, for a machine decorated with two pieces of extra data that never influence its moves:
a tag on every block (0 on the initial blank tape) and a small register carried by the head (0 at the start).  After a block step entered in macro state qs
(2*state + entry side) with register reg on a block of content `old` and tag t, leaving in direction d
with content `new`, the block gets tag F(qs, reg, old, t, new, d) and the head register becomes G(qs, reg, old, t, new, d).  F and G are computed here from the
rung's parameters; nothing about them is read from the certificate.  Because the decorated machine projects onto the real one for ANY F and G, non-halting of the
decorated machine implies non-halting of the real one.  Automaton symbols are (content, tag) pairs, tuples are (qs, reg, symbol, left state, right state).
The history abstraction that generated the automata (run lengths, counters, ...) is irrelevant: only the edge tables are read, and closure is checked directly.
"""
from blockdfa_check import parse_machine

VERSION = 'blockdfa_reg_check-1'
STEP_CAP = 200000
# rung keys read here: they define the decoration, so the checker recomputes it
EVENTS = (0, 1, 3, 4, 5, 6, 7, 10, 12, 16)          # ev: which visits the first counter counts
EXTRAS = (0, 1, 5, 6, 7, 9, 10)                     # ex: third tag component
REGS = (0, 1, 2, 4, 8, 9, 12)                       # rg: head register
EVENTS2 = (2, 3, 4, 5, 6, 7, 8)                     # ue: which visits the second counter counts (only used when um > 1)
# keys that only steer how the search builds its automata (history, caps): accepted and ignored
SEARCH_KEYS = 'Ln Lm La Lz Rn Rm Ra Rz pm pmw wv wt bag bs S T'.split()


def parse_rung(text):
    r = dict(b=1, wd=2, vc=0, vm=3, ev=0, em=0, rm=0, ex=0, keep=0, rg=0, ue=0, um=1, mir=0)
    for tok in text.split():
        k, v = tok.split('=')
        if k in r:
            r[k] = int(v)
        elif k not in SEARCH_KEYS:
            raise ValueError('unknown rung key ' + k)
    if not (1 <= r['b'] <= 8 and 0 <= r['wd'] <= 5 and r['vm'] >= 1 and r['vc'] >= 0 and r['vc'] + r['vm'] <= 60 and r['ev'] in EVENTS and r['ex'] in EXTRAS
            and r['rg'] in REGS and (r['um'] == 1 or r['ue'] in EVENTS2) and 1 <= r['um'] <= 8 and 0 <= r['em'] < 256 and 0 <= r['rm'] < 256
            and r['keep'] in (0, 1) and r['mir'] in (0, 1)):
        raise ValueError('rung parameter out of range')
    return r


def run_from(T, b, q, pos, cells):
    """Run inside one block until the head leaves: ('halt'|'loop'|'timeout',) or ('exit', cells, d, q)."""
    c = list(cells); seen = set()
    for step in range(STEP_CAP):
        act = T[(q, c[pos])]
        if act is None:
            return ('halt',)
        w, d, q = act
        c[pos] = w; pos += d
        if not 0 <= pos < b:
            return ('exit', tuple(c), d, q)
        if step >= 1024:                      # only long excursions are tracked for loops
            key = (q, pos, tuple(c))
            if key in seen:
                return ('loop',)
            seen.add(key)
    return ('timeout',)


def decorate(r, nk, qs, reg, old, t, new, d):
    """(new tag, new register) after a block step: entered in macro state qs with head register reg on content old with tag t, leaving in direction d with content new.
    The tag packs W (last writer states, base 9), V (visit counter), X (extra) and U (second counter)."""
    W, V, X, U = t % 59049, t // 59049 % 64, t // 3779136 % 2097152, t // 3779136 // 2097152
    w = qs + 1
    turn = (qs & 1) == (1 if d == 1 else 0)          # entered from the side it leaves by
    right = d == 1
    changed = old != new
    ix = 4 * int(turn) + 2 * int(right) + int(changed)      # index into the 8-bit event masks
    code = lambda cells: sum(v * nk ** i for i, v in enumerate(cells))
    if r['keep'] and not changed:
        newt = t
    else:
        W2 = (w + 9 * W) % 9 ** r['wd'] if r['wd'] else 0
        ev = r['ev']
        hit = (ev == 0 or (ev == 1 and changed) or (ev == 3 and not turn) or (ev == 4 and W % 9 != w) or (ev == 5 and not turn and right)
               or (ev == 6 and right) or ev == 7 or (ev == 10 and not turn and changed) or (ev == 12 and W % 9 == w) or (ev == 16 and r['em'] >> ix & 1))
        V2 = V
        if (ev == 7 and turn) or (ev == 16 and r['rm'] >> ix & 1):
            V2 = 0
        elif hit and r['vc'] + r['vm'] > 1:             # count exactly up to vc, then modulo vm
            V2 = V + 1
            if V2 >= r['vc'] + r['vm']:
                V2 = r['vc'] + (V + 1 - r['vc']) % r['vm']
        ex = r['ex']
        X2 = 0
        if ex == 1: X2 = old[0]
        elif ex == 5: X2 = reg
        elif ex == 6: X2 = old[0] + nk * (X % nk)
        elif ex == 7: X2 = (X + turn) % 3
        elif ex == 9: X2 = (X + (not turn)) % 2
        elif ex == 10: X2 = 0 if turn else (X + 1) % 4
        U2 = 0
        if r['um'] > 1:
            ue = r['ue']
            hit2 = ((ue == 2 and turn) or (ue == 3 and not turn) or (ue == 4 and right) or (ue == 5 and not right)
                    or ue in (6, 7) or (ue == 8 and not turn and right))
            reset2 = (ue == 6 and turn) or (ue == 7 and changed)
            U2 = 0 if reset2 else (U + 1) % r['um'] if hit2 else U
        newt = W2 + 59049 * V2 + 3779136 * (X2 + 2097152 * U2)
    rg = r['rg']
    nr = 0
    if rg == 1: nr = w
    elif rg == 2: nr = (reg + turn) & 1
    elif rg == 4: nr = code(new) % 4
    elif rg == 8: nr = code(new) % nk
    elif rg == 9: nr = code(old) % nk
    elif rg == 12: nr = V % 8
    return newt, int(nr)


def check(string, cert, max_tuples=3_000_000):
    """Return (ok, message, stats)."""
    try:
        if not isinstance(cert, dict) or cert.get('kind') != 'blockdfa_reg':
            return False, 'unknown certificate kind', {}
        nq, nk, T = parse_machine(string)
        r = parse_rung(cert['rung'])
        b = r['b']
        if cert.get('b') != b:
            return False, 'block size does not match the rung', {}
        if r['mir']:                          # M halts from blank tape iff its left-right mirror image does
            T = {k: (None if v is None else (v[0], -v[1], v[2])) for k, v in T.items()}
        if len(cert['blocks']) != len(cert['tags']):
            return False, 'symbol table lengths differ', {}
        syms = list(zip((tuple(x) for x in cert['blocks']), cert['tags']))
        if not syms or syms[0] != ((0,) * b, 0) or len(set(syms)) != len(syms):
            return False, 'symbol table must start with the untagged blank and have no duplicates', {}
        if any(len(c) != b or any(type(v) is not int or not 0 <= v < nk for v in c) or type(t) is not int or t < 0 for c, t in syms):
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
        for qs, reg, a, x, y in cert['tuples']:
            if not (0 <= qs < 2 * nq and 0 <= reg < 16 and 0 <= a < N and 0 <= x < S and 0 <= y < S):
                return False, 'malformed tuple', {}
            tuples.add((qs, reg, a, x, y))
        if len(tuples) > max_tuples or (0, 0, 0, 0, 0) not in tuples:
            return False, 'too many tuples or start tuple missing', {}
        cache = {}
        for qs, reg, a, x, y in tuples:
            old, t = syms[a]
            if (qs, a) not in cache:
                q, side = divmod(qs, 2)
                cache[(qs, a)] = run_from(T, b, q, b - 1 if side else 0, old)
            res = cache[(qs, a)]
            if res[0] in ('halt', 'timeout'):
                return False, 'a listed tuple halts or exceeds the step cap', {}
            if res[0] == 'loop':
                continue
            _, new, d, q2 = res
            newt, nr = decorate(r, nk, qs, reg, old, t, new, d)
            w = idx.get((new, newt))
            if w is None:
                return False, 'symbol table not closed', {}
            qs2 = 2 * q2 + (0 if d == 1 else 1)
            if d == 1:
                x2 = EL.get((x, w))
                if x2 is None or any((qs2, nr, c, x2, y2) not in tuples for c, y2 in preR.get(y, ())):
                    return False, 'right move not closed', {}
            else:
                y2 = ER.get((y, w))
                if y2 is None or any((qs2, nr, c, x2, y2) not in tuples for c, x2 in preL.get(x, ())):
                    return False, 'left move not closed', {}
        return True, 'closed: %d tuples, %d states, %d symbols, b=%d' % (len(tuples), S, N, b), {'tuples': len(tuples), 'states': S}
    except (KeyError, ValueError, TypeError, IndexError) as e:
        return False, 'malformed certificate: %s' % (e,), {}
