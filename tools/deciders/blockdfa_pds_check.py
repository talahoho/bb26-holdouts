"""Independent checker for one-sided pushdown certificates (kind 'blockdfa_pds').  Shares no code with sweeps/bdfa4_sweep/bdfa4.cpp.

Claim when check() accepts: from the blank tape in state A the machine never reads a halting transition.

The machine is decorated exactly as in blockdfa_mem_check.py (a tag on every block, a small register in the head); the decorated machine projects onto
the real one, so its non-halting implies non-halting of the real machine.  (After mirroring if the rung says so.)  The tape is split at the head:
  * the LEFT part is a stack of symbols read by a DFA from the far blank end (certificate 'edges'; state 0 is the all-blank stack);
  * the RIGHT part, starting with the head block, is a word accepted by an NFA (certificate 'nfa') followed by infinitely many blank symbols.
NFA node 0 is the blank tail.  A node listed as [qs, reg, x] is a control node: macro state qs (2*state + entry side), register reg, left DFA state x.
Invariant proved by the checks below: every configuration reached at a block boundary has a control node (qs, reg, x) matching its state, register and left
stack, from which the NFA reads head block and right stack up to node 0 (the rest being blank).
  start:  (0,0,0) is an NFA transition and (0,0)->0 is a DFA edge.  Without the keys ph/st also (p0,0,0), p0 the control node (0,0,0).
          With them (a late start) the checker itself runs the decorated machine from the blank tape for 1 + st block steps (the head
          starting on cell ph of its block, no halt met) and requires the configuration reached to be covered: the DFA reads the left
          stack to x, the control node of (qs, reg, x) exists and the NFA reads head block and right stack from it to node 0.  The steps
          before it are finite and were simulated, the steps after it are covered by the closure.
          With rs=1 the prefix leaves every tag and the register at 0 (the decoration of the starting configuration is free).
  step:   for each NFA transition (p, a, n) from a control node p, run the block a.  No halt.  If the head leaves rightwards, writing w: the DFA edge
          (x, w) -> x2 exists, and control node p2 = (qs2, reg2, x2) has every outgoing transition of n.  If it leaves leftwards: for EVERY DFA edge
          (x1, c) -> x (the possible blocks now popped from the left stack), p2 = (qs2, reg2, x1) exists and some m has (p2, c, m) and (m, w, n).
"""
from blockdfa_check import parse_machine
from blockdfa_reg_check import run_from
from blockdfa_mem_check import Sum, decorate, parse_rung as parse_mem_rung

VERSION = 'blockdfa_pds_check-2'
SEARCH_KEYS = ('pds', 'pc', 'pcR', 'cg', 'cgm', 'lf', 'wn', 'wr', 'wc', 'wi', 'fo', 'fk')       # only steer the search
START_KEYS = ('ph', 'st', 'rs')        # which configuration the invariant starts from
MAX_PREFIX = 20_000_000


def parse_rung(text):
    toks = text.split()
    r = parse_mem_rung(' '.join(t for t in toks if t.split('=')[0] not in SEARCH_KEYS + START_KEYS))
    given = dict(t.split('=') for t in toks if t.split('=')[0] in START_KEYS)
    r['ph'], r['st'], r['rs'] = (int(given.get(k, 0)) for k in START_KEYS)
    if not (0 <= r['ph'] < r['b'] and 0 <= r['st'] <= MAX_PREFIX and r['rs'] in (0, 1)):
        raise ValueError('start parameter out of range')
    return r


def prefix(T, r, sm, nk, syms, idx):
    """Run the decorated machine from the blank tape for 1 + st block steps, the head starting on cell ph of its block
    (the tape is blank, so any alignment of the blocks is the same machine).  Returns (qs, reg, left, head, right) with the two
    stacks listed from the far end to the head, or a string saying why it cannot be done."""
    b = r['b']
    left, right, head, qs, reg, cache = [], [], 0, 0, 0, {}
    for k in range(r['st'] + 1):
        old, t = syms[head]
        q, side = divmod(qs, 2)
        pos = r['ph'] if k == 0 else (b - 1 if side else 0)
        key = (q, pos, old)
        res = cache.get(key)
        if res is None:
            res = cache[key] = run_from(T, b, q, pos, old)
        if res[0] != 'exit':
            return 'the machine halts, loops or exceeds the step cap inside the prefix'
        _, new, d, q2 = res
        newt, reg = decorate(r, sm, nk, qs, reg, old, t, new, d)
        if r['rs']:                       # forget the tags and the register: any decoration of the real configuration may start it
            newt, reg = 0, 0
        w = idx.get((new, newt))
        if w is None:
            return 'symbol table lacks a prefix symbol'
        qs = 2 * q2 + (0 if d == 1 else 1)
        push, pop = (left, right) if d == 1 else (right, left)
        if w or push:
            push.append(w)
        head = pop.pop() if pop else 0
    return qs, reg, left, head, right


def check(string, cert, max_size=3_000_000):
    """Return (ok, message, stats)."""
    try:
        if not isinstance(cert, dict) or cert.get('kind') != 'blockdfa_pds':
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
        if not (type(S) is int and 1 <= S <= 50_000_000):
            return False, 'bad number of states', {}
        E = {}
        for p, c, q in cert['edges']:
            if not (0 <= p < S and 0 <= q < S and 0 <= c < N) or E.setdefault((p, c), q) != q:
                return False, 'malformed or non-functional edge', {}
        if E.get((0, 0)) != 0:
            return False, 'blank loop missing', {}
        pre = {}
        for (p, c), q in E.items():
            pre.setdefault(q, []).append((c, p))

        nodes = cert['nodes']
        M = len(nodes)
        if M < 1 or M > max_size or nodes[0] != 0:
            return False, 'bad node list (node 0 must be the blank tail)', {}
        control = {}
        for i, v in enumerate(nodes):
            if v == 0:
                continue
            qs, reg, x = v
            if not (0 <= qs < 2 * nq and reg >= 0 and 0 <= x < S) or control.setdefault((qs, reg, x), i) != i:
                return False, 'malformed or duplicate control node', {}
        out = [set() for _ in range(M)]
        count = 0
        for n, c, m in cert['nfa']:
            if not (0 <= n < M and 0 <= c < N and 0 <= m < M):
                return False, 'malformed NFA transition', {}
            out[n].add((c, m)); count += 1
        if count > max_size:
            return False, 'certificate too large', {}
        if (0, 0) not in out[0]:
            return False, 'the blank tail loop is missing', {}
        if not (r['ph'] or r['st']):
            p0 = control.get((0, 0, 0))
            if p0 is None or (0, 0) not in out[p0]:
                return False, 'start configuration not covered', {}
        heads = [dict() for _ in range(M)]          # per node: symbol -> set of targets
        for n in range(M):
            for c, m in out[n]:
                heads[n].setdefault(c, set()).add(m)
        if r['ph'] or r['st']:
            got = prefix(T, r, sm, nk, syms, idx)
            if isinstance(got, str):
                return False, got, {}
            qs, reg, left, head, right = got
            x = 0
            for c in left:
                x = E.get((x, c))
                if x is None:
                    return False, 'start configuration: the left stack leaves the DFA', {}
            p = control.get((qs, reg, x))
            if p is None:
                return False, 'start configuration: no control node', {}
            here = {p}
            for c in [head] + right[::-1]:
                here = set().union(*(heads[n].get(c, ()) for n in here)) if here else here
            if 0 not in here:
                return False, 'start configuration: the right stack is not accepted', {}
        cache = {}
        for (qs, reg, x), p in control.items():
            for a, n in out[p]:
                old, t = syms[a]
                if (qs, a) not in cache:
                    q, side = divmod(qs, 2)
                    cache[(qs, a)] = run_from(T, b, q, b - 1 if side else 0, old)
                res = cache[(qs, a)]
                if res[0] in ('halt', 'timeout'):
                    return False, 'a covered configuration halts or exceeds the step cap', {}
                if res[0] == 'loop':
                    continue
                _, new, d, q2 = res
                newt, reg2 = decorate(r, sm, nk, qs, reg, old, t, new, d)
                w = idx.get((new, newt))
                if w is None:
                    return False, 'symbol table not closed', {}
                qs2 = 2 * q2 + (0 if d == 1 else 1)
                if d == 1:
                    x2 = E.get((x, w))
                    p2 = None if x2 is None else control.get((qs2, reg2, x2))
                    if p2 is None or not out[n] <= out[p2]:
                        return False, 'right move not closed', {}
                else:
                    for c, x1 in pre.get(x, ()):
                        p2 = control.get((qs2, reg2, x1))
                        if p2 is None or not any((w, n) in out[m] for m in heads[p2].get(c, ())):
                            return False, 'left move not closed', {}
        return True, 'closed: %d NFA transitions, %d nodes, %d DFA states, %d symbols, b=%d' % (count, M, S, N, b), {'transitions': count, 'states': S, 'nodes': M}
    except (KeyError, ValueError, TypeError, IndexError) as e:
        return False, 'malformed certificate: %s' % (e,), {}
