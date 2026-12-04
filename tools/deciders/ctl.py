"""CTL decider (closed tape language, sets of blocks per side), SEARCH side.  Our own implementation of the idea behind
Ligocki's CTL1 (Code/CTL1.py), with an independently coded checker (ctl_check.py) so a success is a Proved certificate.

Parameters: block size b, offset o (0 <= o < b: the head starts at position o of block 0), cutoff k >= 1 (number of block
exits simulated from the blank tape before the language is started).
Language, per macro state s = 2*q + e (e = 0: the head entered its block through the left edge, 1: through the right edge):
    AL[s], AH[s], AR[s]  = sets of blocks; a configuration is in it iff every block left of the head block is in AL[s],
    the head block is in AH[s], every block right of it is in AR[s]  (the infinite blank background counts: block 0 is
    in all three sets).
Closure: for every H in AH[s] one macro step (the real machine run inside the block) gives (x, d, s'):
    d = +1: AL[s'] >= AL[s] + {x},  AH[s'] >= AR[s],  AR[s'] >= AR[s]
    d = -1: AR[s'] >= AR[s] + {x},  AH[s'] >= AL[s],  AL[s'] >= AL[s]
A block the machine never leaves ('loop') has no successor; a halting block makes the search fail.
Success: fixed point without a halting block => the machine never halts.  A failure proves nothing.

usage: python3 tools/deciders/ctl.py <id|string> [--b B] [--offset O] [--cutoff K] [--cert FILE]
"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import tm
VERSION = 'ctl-1'


def _start(T, b, o, k, max_steps=5_000_000):
    """Run the real machine from the blank tape until k block exits; return (s, L, H, R) with blocks as tuples,
    L/R lists with the NEAREST block last, trailing (far) blanks removed; or a string error."""
    tape = {}
    q = 0; pos = 0; exits = 0; steps = 0
    cur = (pos + o) // b
    while exits < k:
        if steps > max_steps:
            return 'START_LOOP'
        r = T[(q, tape.get(pos, 0))]
        if r is None:
            return 'HALT_IN_START'
        w, d, q = r
        tape[pos] = w; pos += d; steps += 1
        nb = (pos + o) // b
        if nb != cur:
            exits += 1; cur = nb
    e = 0 if d == 1 else 1
    def blk(j):
        return tuple(tape.get(j * b - o + i, 0) for i in range(b))
    cells = [c for c in tape if tape[c]]
    lo = (min(cells + [pos]) + o) // b; hi = (max(cells + [pos]) + o) // b
    zero = (0,) * b
    L = [blk(j) for j in range(lo, cur)]
    R = [blk(j) for j in range(cur + 1, hi + 1)]
    return 2 * q + e, L, blk(cur), R


class _Macro:
    def __init__(self, T, b):
        self.T, self.b, self.cache = T, b, {}
        self.bound = 2 * b * 6 ** b + 2

    def step(self, s, blk):
        key = (s, blk)
        if key in self.cache:
            return self.cache[key]
        q, e = s >> 1, s & 1
        cells = list(blk); pos = 0 if e == 0 else self.b - 1
        res = 'loop'
        for _ in range(self.bound):
            r = self.T[(q, cells[pos])]
            if r is None:
                res = None; break
            w, d, q = r
            cells[pos] = w; pos += d
            if pos < 0 or pos >= self.b:
                res = (tuple(cells), d, 2 * q + (0 if d == 1 else 1)); break
        self.cache[key] = res
        return res


def decide(string, b=1, offset=0, cutoff=100, max_blocks=3000, secs=30.0):
    t0 = time.time()
    T = tm.parse(string)
    zero = (0,) * b
    st = _start(T, b, offset, cutoff)
    def out(res, **kw):
        d = {'result': res, 'secs': round(time.time() - t0, 3), 'b': b, 'offset': offset, 'cutoff': cutoff}; d.update(kw); return d
    if isinstance(st, str):
        return out('HALT_REACHABLE_IN_ABSTRACTION' if st == 'HALT_IN_START' else 'LIMIT', note=st)
    s0, L, H, R = st
    M = _Macro(T, b)
    table = {}
    def get(s):
        if s not in table:
            table[s] = (set([zero]), set([zero]), set([zero]))
        return table[s]
    AL, AH, AR = get(s0)
    AL.update(L); AR.update(R); AH.add(H)
    changed = True
    while changed:
        changed = False
        for s in list(table):
            AL, AH, AR = table[s]
            for h in list(AH):
                r = M.step(s, h)
                if r is None:
                    return out('HALT_REACHABLE_IN_ABSTRACTION', states=len(table))
                if r == 'loop':
                    continue
                x, d, s2 = r
                BL, BH, BR = get(s2)
                if d == 1:
                    tgt = ((BL, AL | {x}), (BH, AR), (BR, AR))
                else:
                    tgt = ((BR, AR | {x}), (BH, AL), (BL, AL))
                for dst, src in tgt:
                    if not src <= dst:
                        dst |= src; changed = True
            if sum(len(a) for v in table.values() for a in v) > max_blocks or time.time() - t0 > secs:
                return out('LIMIT', states=len(table))
    cert = {'kind': 'ctl', 'b': b, 'offset': offset, 'cutoff': cutoff,
            'table': {str(s): [sorted(list(x) for x in a) for a in v] for s, v in sorted(table.items())}}
    return out('PROVED_NONHALT', states=len(table), cert=cert)


def main():
    import argparse, json
    ap = argparse.ArgumentParser()
    ap.add_argument('machine'); ap.add_argument('--b', type=int, default=1); ap.add_argument('--offset', type=int, default=0)
    ap.add_argument('--cutoff', type=int, default=100); ap.add_argument('--cert')
    a = ap.parse_args()
    s = a.machine
    if s.isdigit(): s = tm.from_list(int(s))
    r = decide(tm.validate(s), a.b, a.offset, a.cutoff)
    cert = r.pop('cert', None)
    print(r)
    if cert:
        import ctl_check
        print('independent check:', ctl_check.check(s, cert)[:2])
        if a.cert: json.dump(cert, open(a.cert, 'w'))


if __name__ == '__main__':
    main()
