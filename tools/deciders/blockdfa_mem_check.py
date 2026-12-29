"""Independent checker for block-DFA certificates with head memory (kind 'blockdfa_mem').  Shares no code with sweeps/bdfa3_sweep/bdfa3.cpp.

Claim when check() accepts: from the blank tape in state A the machine never reads a halting transition.

Same closure argument as blockdfa_reg_check.py.  Every block carries a tag (0 on the blank tape) and the head carries a register (0 at the start).
After a block step (entered in macro state qs = 2*state + entry side, register reg, block content `old` with tag t, leaving in direction d with content `new`)
the block gets tag F(qs, reg, old, t, new, d) and the register becomes G(qs, reg, old, t, new, d).  F and G are computed here from the rung alone.
The decorated machine projects onto the real one for ANY F and G, so its non-halting implies non-halting of the real machine.
The register holds up to two small counters / memories and optionally a whole-tape sum ("clock") of a value per written block; tags store the register.
Only the edge tables of the certificate are read for the two automata; closure is checked directly on the listed tuples.
"""
from blockdfa_check import parse_machine
from blockdfa_reg_check import run_from

VERSION = 'blockdfa_mem_check-1'
M64 = (1 << 64) - 1
EVENTS = (0, 1, 3, 6, 7, 10, 12, 16)
EXTRAS = (0, 5, 6, 7, 11, 12, 13, 15)
MEMS = (0, 1, 2, 3, 5, 6, 9, 10, 11, 13, 15, 19, 20, 21, 26, 42)        # head memory components (rg, rg2)
SUMS = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 14, 15, 16, 20)                  # whole-tape sums (gf)
USED = 'b wd vc vm ev em rm ex keep rg rg2 wk ue um mir gf gm gs wv wv2'.split()
SEARCH_ONLY = 'Ln Lm La Lz Rn Rm Ra Rz pm pmw wt bag bs S T br bk bm ht hk hm hp hx hs xs xm'.split()   # only steer automaton generation


def parse_rung(text):
    r = dict.fromkeys(USED, 0)
    r.update(b=1, wd=2, vm=3, um=1, gm=2)
    for tok in text.split():
        k, v = tok.split('=')
        if k in r:
            r[k] = int(v)
        elif k not in SEARCH_ONLY:
            raise ValueError('unknown rung key ' + k)
    ok = (1 <= r['b'] <= 8 and 0 <= r['wd'] <= 5 and r['vc'] >= 0 and r['vm'] >= 1 and r['vc'] + r['vm'] <= 60 and r['ev'] in EVENTS and r['ex'] in EXTRAS
          and r['rg'] in MEMS and r['rg2'] in MEMS and r['gf'] in SUMS and 1 <= r['gm'] <= 1024 and 1 <= r['um'] <= 8 and 0 <= r['ue'] <= 8
          and 0 <= r['wk'] <= 8 and r['keep'] in (0, 1) and r['mir'] in (0, 1) and 0 <= r['em'] < 256 and 0 <= r['rm'] < 256 and r['gs'] >= 0 and r['wv'] >= 0 and r['wv2'] >= 0)
    if not ok:
        raise ValueError('rung parameter out of range')
    return r


def splitmix(x):
    x ^= x >> 30; x = x * 0xbf58476d1ce4e5b9 & M64
    x ^= x >> 27; x = x * 0x94d049bb133111eb & M64
    return x ^ (x >> 31)


def mem_size(k, nk):
    return {0: 1, 1: 4, 2: 2, 3: 2, 5: 4, 6: 2, 9: 4, 10: nk, 11: nk, 13: 9, 15: nk * nk, 19: nk * nk, 20: nk * nk, 21: nk, 26: 1 << nk, 42: 8}[k]


def mem_next(k, m, nk, qs, d, turn, changed, c, o, t):
    """Next value of one memory component.  c, o: new and old last cell of the block."""
    if k == 0: return 0
    if k == 1: return qs
    if k == 2: return (m + turn) % 2
    if k == 3: return (m + 1) % 2
    if k == 5: return (m + turn) % 4
    if k == 6: return (m + changed) % 2
    if k == 9: return (m + (1 if d == 1 else 3)) % 4     # up on a right exit, down on a left exit
    if k == 10: return c
    if k == 11: return o
    if k == 13: return t % 9
    if k == 15: return (m % nk) * nk + c
    if k == 19: return (m % nk) * nk + c if turn else m
    if k == 20: return (m // nk) * nk + c if d == 1 else c * nk + m % nk
    if k == 21: return c if turn else m
    if k == 26: return m ^ (1 << c) ^ (1 << o)
    if k == 42: return (m + (turn and t == 0)) % 8
    raise ValueError('memory kind')


class Sum:
    """The whole-tape sum: a value phi(block) in a finite abelian group (twisted by the position when gf = 20)."""

    def __init__(self, r, nk):
        self.f, self.m, self.seed, self.w, self.w2, self.nk = r['gf'], r['gm'], r['gs'], r['wv'], r['wv2'], nk
        f, m = self.f, self.m
        self.size = {0: 1, 1: 32, 2: 243, 3: 16, 4: 256, 6: 256, 8: 16, 14: 64}.get(f, m * m if f in (15, 16) else m)
        if f == 7 and m & (m - 1):
            raise ValueError('gm must be a power of two')
        if f == 20:
            self.alpha = self.seed % 256
            if m not in (2, 3, 5, 7, 11, 13) or not 1 <= self.alpha < m:
                raise ValueError('bad base for the positional sum')

    def phi(self, cells, t):
        f, m, nk = self.f, self.m, self.nk
        code = sum(v * nk ** i for i, v in enumerate(cells))
        if code == 0 and t == 0:
            return 0
        c, w, w1, V = code % nk, t % 9, t // 9 % 9, t // 59049 % 64
        dig = lambda word, i: (word >> (3 * i) & 7) % m
        if f == 1: return 1 << (c - 1) if c else 0
        if f == 2: return 3 ** (c - 1) if c else 0
        if f == 3: return 1 << (w - 1) if w else 0
        if f == 4: return 1 << ((c % 2) * 4 + w - 1) if w else 0
        if f == 5: return dig(self.w, c)
        if f == 6: return 1 << (V % 8) if t else 0
        if f == 7: return splitmix((self.seed << 40 ^ c << 8 ^ w) & M64) & (m - 1)
        if f == 8: return 1 << (w1 - 1) if w1 else 0
        if f == 9: return int(c != 0) % m
        if f == 14: return (1 << (c - 1) if c else 0) | (32 if w and (w - 1) % 2 == 0 else 0)
        if f == 15: return dig(self.w, c) + m * dig(self.w2, c) if c else 0
        if f == 16: return dig(self.w, c) + m * (dig(self.w2, (w - 1) % 4) if w else 0) if c else 0
        if f == 20: return dig(self.w, c)
        return 0

    def update(self, g, old, t, new, newt, d):
        f, m = self.f, self.m
        if f == 0:
            return 0
        a, b = self.phi(old, t), self.phi(new, newt)
        if f == 2:                                   # five counters mod 3
            return sum(((g // 3 ** i - a // 3 ** i + b // 3 ** i) % 3) * 3 ** i for i in range(5))
        if f in (15, 16):                            # two counters mod m
            return (g % m - a % m + b % m) % m + m * ((g // m - a // m + b // m) % m)
        if f in (5, 9):
            return (g - a + b) % m
        if f == 20:                                  # head-relative value in base alpha modulo the prime m
            factor = pow(self.alpha, -1, m) if d == 1 else self.alpha
            return factor * ((g - a + b) % m) % m
        return g ^ a ^ b


def decorate(r, sm, nk, qs, reg, old, t, new, d):
    """(new tag, new register).  The tag packs W (last writer states, base 9), V (visit counter), X (stored register) and U (second counter)."""
    W, V, X, U = t % 59049, t // 59049 % 64, t // 3779136 % 2097152, t // 3779136 // 2097152
    w = qs + 1
    right = d == 1
    turn = int((qs % 2 == 1) == right)               # entered from the side it leaves by
    changed = int(old != new)
    ix = 4 * turn + 2 * int(right) + changed
    if r['keep'] and not changed:
        newt = t
    else:
        W2 = (w + 9 * W) % 9 ** r['wd'] if r['wd'] else 0
        wk = r['wk']
        if not (wk == 0 or (wk == 1 and changed) or (wk == 2 and turn) or (wk == 3 and not turn) or (wk == 4 and W % 9 != w)
                or (wk == 5 and right) or (wk == 6 and not right) or (wk == 7 and (changed or turn)) or (wk == 8 and W == 0)):
            W2 = W
        ev = r['ev']
        hit = (ev == 0 or (ev == 1 and changed) or (ev == 3 and not turn) or (ev == 6 and right) or ev == 7 or (ev == 10 and not turn and changed)
               or (ev == 12 and W % 9 == w) or (ev == 16 and r['em'] >> ix & 1))
        V2 = V
        if (ev == 7 and turn) or (ev == 16 and r['rm'] >> ix & 1):
            V2 = 0
        elif hit and r['vc'] + r['vm'] > 1:
            V2 = V + 1
            if V2 >= r['vc'] + r['vm']:
                V2 = r['vc'] + (V + 1 - r['vc']) % r['vm']
        ex = r['ex']
        X2 = 0
        if ex == 5: X2 = reg
        elif ex == 6: X2 = old[0] + nk * (X % nk)
        elif ex == 7: X2 = (X + turn) % 3
        elif ex == 11: X2 = reg * nk + old[0]
        elif ex == 12: X2 = reg if changed else X % 256
        elif ex == 13: X2 = reg if turn else X % 256
        elif ex == 15: X2 = reg * 2 + turn
        U2 = 0
        if r['um'] > 1:
            ue = r['ue']
            hit2 = (ue == 0 or (ue == 2 and turn) or (ue == 3 and not turn) or (ue == 4 and right) or (ue == 5 and not right)
                    or ue in (6, 7) or (ue == 8 and not turn and right))
            reset2 = (ue == 6 and turn) or (ue == 7 and changed)
            U2 = 0 if reset2 else (U + 1) % r['um'] if hit2 else U
        newt = W2 + 59049 * V2 + 3779136 * (X2 + 2097152 * U2)
    n1 = mem_size(r['rg'], nk)
    local, g = divmod(reg, sm.size)
    c = sum(v * nk ** i for i, v in enumerate(new)) % nk
    o = sum(v * nk ** i for i, v in enumerate(old)) % nk
    nl = mem_next(r['rg'], local % n1, nk, qs, d, turn, changed, c, o, t)
    if r['rg2']:
        nl += n1 * mem_next(r['rg2'], local // n1, nk, qs, d, turn, changed, c, o, t)
    return newt, nl * sm.size + sm.update(g, old, t, new, newt, d)


def check(string, cert, max_tuples=3_000_000):
    """Return (ok, message, stats)."""
    try:
        if not isinstance(cert, dict) or cert.get('kind') != 'blockdfa_mem':
            return False, 'unknown certificate kind', {}
        nq, nk, T = parse_machine(string)
        r = parse_rung(cert['rung'])
        sm = Sum(r, nk)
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
            if not (0 <= qs < 2 * nq and 0 <= reg < 1024 and 0 <= a < N and 0 <= x < S and 0 <= y < S):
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
            newt, nr = decorate(r, sm, nk, qs, reg, old, t, new, d)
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
