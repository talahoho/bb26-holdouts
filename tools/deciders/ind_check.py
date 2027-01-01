#!/usr/bin/env python3
"""Independent checker for the inductive accelerator certificates (tools/ind/ind.cpp).  Shares no code with the search.

Soundness.  The machine is run as a block macro machine on a run-length tape whose exponents are linear forms
c + sum(k_i * v_i) with v_i ranging over all integers >= 0.  Every statement is re-established from the machine string:
  1. Loop rules.  Each rule is proved by symbolic simulation from its own left-hand side, with an opaque wall below the
     blocks it mentions (reading the wall rejects), using only rules proved before it.  Applying a rule k times is by
     induction on k: residues are preserved (delta divisible by the modulus) and every decreasing exponent is still at
     least its bound at the last application.
  2. The blank tape reaches the first anchor configuration A(w0, n0), where A(w, n) = fixed prefix, block^n, word w.
  3. Round map.  Each entry (w, r) is proved symbolically: A(w, D*y+r), all y >= ymin, reaches (after at least one
     step) A(w', A*y+C), or halts.
  4a. Halting: the rounds are iterated exactly from n0 (bounds checked one by one while n < D*(M+1), M the largest
     bound; afterwards every entry sends y >= M to an image >= D*M, so all bounds keep holding), by divide and conquer
     on n modulo powers of D, and the entry reached at the stated round is a halting one.
  4b. Non-halting: from the configuration after the stated number of rounds, the set of (word, residue) closed under
     all entries contains no halting entry, and every image stays above every bound of the set.
Direct certificates (infinite rule, runaway, loop inside a block, halt) are replayed with the proved rules.
Step counts of halting certificates are not computed: the certificate states the halting round.
"""
import sys
try:
    from gmpy2 import mpz
except ImportError:          # exact, only slower
    mpz = int

VERSION = 'ind-check-1'

WALL = 'wall'          # unknown tape beyond a rule's window: reading it is an error


class Bad(Exception):
    pass


def need(cond, what):
    if not cond:
        raise Bad(what)


def lin(c=0, **kw):
    d = {'': c}
    d.update(kw)
    return d


def add(a, b, k=1):
    r = dict(a)
    for v, x in b.items():
        r[v] = r.get(v, 0) + k * x
    return {v: x for v, x in r.items() if x or v == ''}


def const(e):
    return e[''] if len(e) == 1 else None


def lowest(e, mins):
    """minimum of e over the domain, or None if unbounded below"""
    s = e['']
    for v, x in e.items():
        if v:
            if x < 0:
                return None
            s += x * mins[v]
    return s


class Machine:
    def __init__(self, code, b):
        self.b = b
        self.t = {}
        for q, row in enumerate(code.split('_')):
            for s in range(len(row) // 3):
                c = row[3 * s:3 * s + 3]
                if c[0] != '-':
                    self.t[q, s] = (int(c[0]), 1 if c[1] == 'R' else 0, ord(c[2]) - 65)
        self.cache = {}

    def block(self, q, d, sym):
        """run inside one block; returns ('ok', q, d, newsym) | ('halt',) | ('loop',)"""
        key = q, d, sym
        if key in self.cache:
            return self.cache[key]
        cells = [int(ch) for ch in sym]
        pos = 0 if d else self.b - 1
        st = q
        seen = set()
        while 0 <= pos < self.b:
            conf = (st, pos, tuple(cells))
            if conf in seen:
                r = ('loop',)
                break
            seen.add(conf)
            tr = self.t.get((st, cells[pos]))
            if tr is None:
                r = ('halt', '%s%d' % (chr(65 + st), cells[pos]))
                break
            cells[pos], mv, st = tr
            pos += 1 if mv else -1
        else:
            r = ('ok', st, 1 if pos >= self.b else 0, ''.join(map(str, cells)))
        self.cache[key] = r
        return r


class Tape:
    """two stacks of [symbol, exponent]; top of stack = next to the head. side 1 = right of the head"""

    def __init__(self, q, d, left=(), right=(), mins=None):
        self.q, self.d = q, d
        self.s = [[list(x) for x in left], [list(x) for x in right]]
        self.mins = mins or {}

    def positive(self, e):
        m = lowest(e, self.mins)
        return m is not None and m >= 1

    def push(self, m, side, sym, e):
        st = self.s[side]
        if not st:
            if sym != '0' * m.b:
                st.append([sym, e])
        elif st[-1][0] == sym:
            st[-1][1] = add(st[-1][1], e)
        else:
            st.append([sym, e])

    def step(self, m):
        s = self.d
        st = self.s[s]
        blank = '0' * m.b
        if st and st[-1][0] == WALL:
            raise Bad('read beyond the window of a rule')
        sym = st[-1][0] if st else blank
        r = m.block(self.q, self.d, sym)
        if r[0] != 'ok':
            if r[0] == 'halt':
                m.halt_cell = r[1]
            return r[0]
        _, q, d, new = r
        chain = q == self.q and d == self.d
        if not st:
            need(not chain, 'runaway')
            self.push(m, 1 - s if d == self.d else s, new, lin(1))
        elif chain:
            e = st.pop()[1]
            self.push(m, 1 - s, new, e)
        else:
            rem = add(st[-1][1], lin(1), -1)
            if const(rem) == 0:
                st.pop()
            else:
                need(self.positive(rem), 'exponent may reach 0')
                st[-1][1] = rem
            self.push(m, 1 - s if d == self.d else s, new, lin(1))
        self.q, self.d = q, d
        return 'ok'


class Rule:
    def __init__(self, line):
        head, left, right = line.split('|')
        _, q, d, e0, e1 = head.split()
        self.q, self.d = int(q), int(d)
        self.exact = [e0 == '1', e1 == '1']
        self.side = []
        for txt in (left, right):
            blocks = []                      # listed from the head outwards
            for tok in txt.split():
                f = tok.split(':')
                if f[1] == 'l':
                    blocks.append((f[0], None, int(f[2])))
                else:
                    blocks.append((f[0], tuple(map(int, f[2:])), None))   # (m, res, xmin, delta)
            self.side.append(blocks)

    def verify(self, m, earlier):
        mins, start, goal = {}, [[], []], [[], []]
        n = 0
        for s in (0, 1):
            for sym, var, litv in self.side[s]:
                if var is None:
                    need(litv >= 1, 'literal < 1')
                    start[s].append([sym, lin(litv)])
                    goal[s].append([sym, lin(litv)])
                    continue
                mod, res, xmin, delta = var
                need(mod >= 1 and delta % mod == 0, 'delta not divisible by modulus')
                need(xmin % mod == res % mod and xmin >= 1, 'bad xmin')
                need(xmin + delta >= 1, 'target may vanish')
                v = 't%d' % n
                n += 1
                mins[v] = 0
                start[s].append([sym, lin(xmin, **{v: mod})])
                goal[s].append([sym, lin(xmin + delta, **{v: mod})])
        for s in (0, 1):
            if not self.exact[s]:
                start[s].append([WALL, lin(1)])
                goal[s].append([WALL, lin(1)])
            start[s].reverse()
            goal[s].reverse()
        t = Tape(self.q, self.d, start[0], start[1], mins)
        for _ in range(200000):
            r = advance(m, t, earlier)
            need(r == 'ok', 'rule proof: ' + r)
            if t.q == self.q and t.d == self.d and t.s == goal:
                return
        raise Bad('rule proof does not close')

    def apply(self, t):
        """apply as often as possible: None (not applicable), 'inf', or 'ok'"""
        if t.q != self.q or t.d != self.d:
            return None
        hits = []
        for s in (0, 1):
            st, pat = t.s[s], self.side[s]
            if len(st) < len(pat) or (self.exact[s] and len(st) != len(pat)):
                return None
            for i, (sym, var, litv) in enumerate(pat):
                have, e = st[-1 - i]
                if have != sym:
                    return None
                if var is None:
                    if const(e) != litv:
                        return None
                    continue
                mod, res, xmin, delta = var
                if any(x % mod for v, x in e.items() if v) or e[''] % mod != res:
                    return None
                low = lowest(e, t.mins)
                if low is None or low < xmin:
                    return None
                hits.append((s, i, e, xmin, delta))
        dec = [h for h in hits if h[4] < 0]
        if not dec:
            return 'inf'
        for _, _, e, xmin, delta in dec:       # choose the limiting block
            d = -delta
            if any(x % d for v, x in e.items() if v):
                continue
            k = {v: x // d for v, x in e.items() if v}
            k[''] = (e[''] - xmin) // d + 1
            ok = True
            for _, _, e2, xmin2, delta2 in dec:
                last = add(add(e2, k, delta2), lin(xmin2 + delta2), -1)     # e2+(k-1)*delta2-xmin2 >= 0
                low = lowest(last, t.mins)
                if low is None or low < 0:
                    ok = False
                    break
            if not ok:
                continue
            need((lowest(k, t.mins) or 0) >= 1, 'application count < 1')
            for s, i, e2, _, delta2 in hits:
                if delta2:
                    t.s[s][-1 - i][1] = add(e2, k, delta2)
            for s in (0, 1):
                keep = len(t.s[s]) - len(self.side[s])
                tail = t.s[s][keep:]
                del t.s[s][keep:]
                for sym, e2 in tail:
                    if const(e2) != 0:
                        need(t.positive(e2), 'exponent may reach 0 after a rule')
                        t.push(_machine, s, sym, e2)
            return 'ok'
        return None


_machine = None


def advance(m, t, rules):
    top = [t.s[s][-1][0] if t.s[s] else None for s in (0, 1)]
    for r in rules.get((t.q, t.d, top[0], top[1]), ()):
        a = r.apply(t)
        if a:
            return a
    for side in (0, 1):
        if t.s[side]:
            key = [t.q, t.d, top[0], top[1]]
            key[2 + side] = None
            for r in rules.get(tuple(key), ()):
                a = r.apply(t)
                if a:
                    return a
    return t.step(m)


def index(rules, r):
    key = (r.q, r.d, r.side[0][0][0] if r.side[0] else None, r.side[1][0][0] if r.side[1] else None)
    rules.setdefault(key, []).append(r)


def parse_word(txt):
    return tuple((a, int(b)) for a, b in (tok.split(':') for tok in txt.split()))


def check_text(text):
    """verify a certificate; returns the facts established, raises Bad / KeyError / ValueError if not accepted"""
    global _machine
    lines = text.splitlines()
    need(lines[0].startswith('machine '), 'no machine line')
    code = lines[0].split()[1]
    b = int(lines[1].split()[1])
    _, verdict, how = lines[2].split()
    m = _machine = Machine(code, b)
    rules, nrules, proved = {}, 0, []
    entries, info, halting = {}, {}, None
    closed = None
    for ln in lines[3:]:
        if ln.startswith('rule '):
            r = Rule(ln)
            r.verify(m, rules)
            index(rules, r)
            proved.append(r)
            nrules += 1
        elif ln.startswith('template '):
            f = ln.split()
            info.update(q=int(f[1]), d=int(f[2]), bsym=f[3], D=int(f[5]), n0=mpz(f[9]))
        elif ln.startswith('prefix'):
            info['prefix'] = parse_word(ln[6:])
        elif ln.startswith('word0'):
            info['word0'] = parse_word(ln[5:])
        elif ln.startswith('entry '):
            head, wtxt, rest = ln.split(' |', 2)
            r = int(head.split()[1])
            w = parse_word(wtxt)
            need((w, r) not in entries, 'duplicate entry')
            if rest.strip().startswith('HALT'):
                entries[w, r] = ('halt', int(rest.split()[1]))
            else:
                w2, nums = rest.split('|')
                entries[w, r] = ('go', parse_word(w2)) + tuple(map(int, nums.split()))
        elif ln.startswith('halting_round '):
            f = ln.split()
            halting = int(f[1])
        elif ln.startswith('closed_map '):
            closed = int(ln.split()[1])
        elif ln.startswith('direct_steps '):
            pass
        else:
            raise Bad('unknown line ' + ln[:40])

    if how in ('direct', 'runaway', 'block-loop', 'infinite-rule'):
        t = Tape(0, 1)
        for i in range(3000000):
            try:
                r = advance(m, t, rules)
            except Bad as ex:
                need(str(ex) == 'runaway' and verdict == 'NONHALT', str(ex))
                return dict(verdict=verdict, how=how, rules=nrules)
            if r == 'halt':
                need(verdict == 'HALT', 'halts')
                return dict(verdict=verdict, how=how, rules=nrules, halt_cell=m.halt_cell, block_steps=i)
            if r in ('loop', 'inf'):
                need(verdict == 'NONHALT', r)
                return dict(verdict=verdict, how=how, rules=nrules)
        raise Bad('direct run did not finish')

    D, q, d, bsym, prefix = info['D'], info['q'], info['d'], info['bsym'], info['prefix']
    need(D >= 1, 'D')

    def anchor(w, e):
        blocks = [[s, lin(k)] for s, k in prefix] + [[bsym, e]] + [[s, lin(k)] for s, k in w]
        blocks.reverse()
        t = Tape(q, d, mins={'y': 0})
        t.s[1 - d] = blocks
        return t

    def same(a, c):
        return a.q == c.q and a.d == c.d and a.s == c.s

    # 2. blank tape to the first anchor
    goal = anchor(info['word0'], lin(int(info['n0'])))

    def reached(use, limit):
        t = Tape(0, 1)
        for _ in range(limit):
            if advance(m, t, use) != 'ok':
                return False
            if same(t, goal):
                return True
        return False
    # with the proved rules; a rule may jump over the configuration, so else by plain block steps
    need(reached(rules, 1000000) or reached({}, 3000000), 'first anchor not reached')

    # 3. entries
    halts = {}
    for (w, r), ent in entries.items():
        need(0 <= r < D, 'residue')
        ymin = ent[1] if ent[0] == 'halt' else ent[4]
        need(ymin >= 0 and D * ymin + r >= 1, 'ymin')
        goal = None
        if ent[0] == 'go':
            _, w2, A, C, _ = ent
            need(A >= D and A * ymin + C >= 1, 'shrinking entry')
            goal = anchor(w2, lin(A * ymin + C, y=A))

        def prove(use):
            t = anchor(w, lin(D * ymin + r, y=D))         # y shifted to start at ymin
            for _ in range(100000):
                res = advance(m, t, use)
                if res == 'halt':
                    need(ent[0] == 'halt', 'unexpected halt')
                    halts[w, r] = m.halt_cell
                    return
                need(res == 'ok', 'entry: ' + res)
                if goal and same(t, goal):
                    return
            raise Bad('entry does not close')
        for k in range(len(proved), -1, -1):
            use = {}
            for rule in proved[:k]:
                index(use, rule)
            try:
                prove(rules if k == len(proved) else use)
                break
            except Bad:
                if k == 0:
                    raise

    # 4. iteration
    w, n = info['word0'], info['n0']
    maxymin = max(e[1] if e[0] == 'halt' else e[4] for e in entries.values())
    done = 0
    stop = closed if verdict == 'NONHALT' else halting
    need(stop is not None and 0 <= stop, 'no stated round')
    while done < stop and (verdict == 'NONHALT' or n < D * (maxymin + 1)):
        r = int(n % D)
        ent = entries[w, r]
        need(ent[0] == 'go' and (n - r) // D >= ent[4], 'below bound at the start')
        n = ent[2] * ((n - r) // D) + ent[3]
        w = ent[1]
        done += 1
    if verdict == 'NONHALT':
        maxymin = 0
        todo, seen = [(w, int(n % D))], {(w, int(n % D))}
        while todo:                       # largest lower bound inside the closed set
            ent = entries[todo.pop()]
            need(ent[0] == 'go', 'halting entry inside the closed set')
            maxymin = max(maxymin, ent[4])
            for y in range(D):
                key = ent[1], (ent[2] * y + ent[3]) % D
                if key not in seen:
                    seen.add(key)
                    todo.append(key)
        need(n >= D * maxymin, 'not yet above all bounds')
        todo = [(w, int(n % D))]
        seen = set(todo)
        while todo:
            ent = entries[todo.pop()]
            need(ent[0] == 'go', 'halting entry inside the closed set')
            need(ent[2] * maxymin + ent[3] >= D * maxymin + D - 1, 'image may leave the domain')
            for y in range(D):
                key = ent[1], (ent[2] * y + ent[3]) % D
                if key not in seen:
                    seen.add(key)
                    todo.append(key)
        return dict(verdict=verdict, how=how, rules=nrules, entries=len(entries), D=D, closed=len(seen))

    need(verdict == 'HALT' and halting is not None, 'no halting round')
    pD = D.bit_length() - 1 if D & (D - 1) == 0 else 0
    lo = (lambda x, k: x & ((mpz(1) << (k * pD)) - 1)) if pD else (lambda x, k: x % mpz(D) ** k)
    hi = (lambda x, k: x >> (k * pD)) if pD else (lambda x, k: x // mpz(D) ** k)

    def jump(w, x, K):
        """K rounds from word w, x = exponent modulo D^(K+1): (word, exact image of x, product of A)"""
        if K <= 40:
            x = int(x)
            P = 1
            for _ in range(K):
                r = x % D
                ent = entries[w, r]
                need(ent[0] == 'go', 'halts before the stated round')
                x = ent[2] * ((x - r) // D) + ent[3]
                P *= ent[2]
                w = ent[1]
            return w, mpz(x), mpz(P)
        a = K // 2
        c = K - a
        w, y1, P1 = jump(w, lo(x, a + 1), a)
        z = y1 + P1 * D * hi(x, a + 1)
        w, y2, P2 = jump(w, lo(z, c + 1), c)
        return w, y2 + P2 * D * hi(z, c + 1), P1 * P2

    closed_up = all(e[0] == 'halt' or e[2] * maxymin + e[3] >= D * maxymin for e in entries.values())
    if done < halting and not closed_up:
        # no invariant (some round can shrink): iterate every round and check its bound
        need(halting <= 20000000, 'too many rounds to check one by one')
        while done < halting:
            r = int(n % D)
            ent = entries[w, r]
            need(ent[0] == 'go' and (n - r) // D >= ent[4], 'below bound')
            n = ent[2] * ((n - r) // D) + ent[3]
            w = ent[1]
            done += 1
    K = halting - done
    w, y, P = jump(w, lo(n, K + 1), K)
    final = y + P * D * hi(n, K + 1)          # exact exponent at the halting round
    r = int(final % D)
    need(entries[w, r][0] == 'halt', 'no halt at the stated round')
    return dict(verdict=verdict, how=how, rules=nrules, entries=len(entries), D=D, round=halting,
                halt_cell=halts[w, r],
                final_bits=final.bit_length(), log10_final=int((final.bit_length() - 1) * 0.30102999566398119521))


def check(string, cert):
    """deciders contract: (ok, message, stats).  cert = {'kind': 'ind', 'text': <certificate file>}"""
    try:
        text = cert['text']
        need(text.split('\n', 1)[0] == 'machine ' + string, 'certificate is for another machine')
        st = check_text(text)
    except Exception as ex:                    # malformed input is a rejection, never an acceptance
        return False, 'rejected: %r' % (ex,), {}
    return True, '%s by %s' % (st['verdict'], st['how']), st


if __name__ == '__main__':
    for p in sys.argv[1:]:
        try:
            print(p, 'ACCEPTED', check_text(open(p).read()))
        except (Bad, KeyError, ValueError, IndexError) as ex:
            print(p, 'REJECTED', repr(ex))
