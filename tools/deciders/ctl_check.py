"""Independent checker for CTL certificates (kind 'ctl').  Shares no code with ctl.py.

Certificate: b (block size), offset o (0 <= o < b), cutoff k >= 1, table: {macro state s (string of 2*q+e): [AL, AH, AR]},
each a list of blocks (lists of b cells).  Cells are numbered from 0 (start); cell c lies in block floor((c+o)/b) at
position (c+o) mod b, so the head starts at position o of block 0.

Claim: from the blank tape in state A the machine never reaches a halting transition.
Argument.  (1) The checker simulates the REAL machine until it has left a block k times; at that moment the head sits on
an edge of its block (right edge entry => e = 0 and the head is on position 0; left => e = 1, position b-1), the real
configuration is (s, L, H, R) with L / R the blocks left / right of the head block (blank outside the written region).
(2) Language of s: configurations whose left blocks all lie in AL[s], head block in AH[s], right blocks in AR[s].  Every
set contains the blank block (the infinite background).  (3) The checker requires: the configuration of (1) is in the
language of its s; for every s and every H in AH[s] the real machine, started on the entry edge of H in state q, either
(a) reaches a halting transition: REJECT, (b) repeats a (state, position, block) triple without leaving: no successor
(it never halts and never leaves), or (c) leaves the block writing block x with new state q' and direction d; then the
successor configuration must lie in the language of s' = 2q' + (d==1 ? 0 : 1): for d = +1 the old left blocks plus x
(AL[s] + x), the new head block taken from the right side (AR[s], and blank when that side is exhausted: blank is in the
set), the right blocks AR[s]; mirrored for d = -1.  Containments are checked as set inclusions.  By induction every real
configuration after the k-th exit is in the language of its macro state, none of which contains a halting block, so the
machine never halts; the first k exits are simulated here and did not halt.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import tm
VERSION = 'ctl_check-1'


def check(string, cert, max_start_steps=5_000_000, max_blocks=200_000):
    try:
        if cert.get('kind') != 'ctl':
            return False, 'unknown certificate kind', {}
        b = int(cert['b']); o = int(cert['offset']); k = int(cert['cutoff'])
        if b < 1 or not 0 <= o < b or k < 1:
            return False, 'bad parameters', {}
        T = tm.parse(string)
        zero = (0,) * b
        table = {}
        for key, trio in cert['table'].items():
            s = int(key)
            if not 0 <= s <= 3 or len(trio) != 3:
                return False, 'bad macro state or table row', {}
            sets = []
            for blocks in trio:
                st = set()
                for x in blocks:
                    x = tuple(x)
                    if len(x) != b or any((not isinstance(c, int)) or not 0 <= c <= 5 for c in x):
                        return False, 'bad block', {}
                    st.add(x)
                if zero not in st:
                    return False, 'blank block missing from a set', {}
                sets.append(st)
            table[s] = sets
        if sum(len(a) for v in table.values() for a in v) > max_blocks:
            return False, 'certificate too large', {}
        # (1) real simulation up to the k-th block exit
        tape = {}; q = 0; pos = 0; exits = 0; steps = 0; cur = o // b; d = 1
        while exits < k:
            steps += 1
            if steps > max_start_steps:
                return False, 'start simulation too long', {}
            r = T[(q, tape.get(pos, 0))]
            if r is None:
                return False, 'machine halts during the first %d block exits' % k, {}
            w, d, q = r
            tape[pos] = w; pos += d
            nb = (pos + o) // b
            if nb != cur:
                exits += 1; cur = nb
        s0 = 2 * q + (0 if d == 1 else 1)
        if s0 not in table:
            return False, 'start macro state %d missing' % s0, {}
        lo = min([c for c in tape] + [pos]); hi = max([c for c in tape] + [pos])
        jlo = (lo + o) // b; jhi = (hi + o) // b
        def blk(j):
            return tuple(tape.get(j * b - o + i, 0) for i in range(b))
        AL, AH, AR = table[s0]
        if any(blk(j) not in AL for j in range(jlo, cur)) or blk(cur) not in AH or any(blk(j) not in AR for j in range(cur + 1, jhi + 1)):
            return False, 'start configuration not in the language', {}
        # (3) closure
        for s, (AL, AH, AR) in table.items():
            q0 = s >> 1; e = s & 1
            for h in AH:
                cells = list(h); p = 0 if e == 0 else b - 1; qq = q0
                seen = set(); res = None
                while True:
                    if p < 0 or p >= b:
                        dd = 1 if p >= b else -1
                        res = (tuple(cells), dd, qq); break
                    key = (qq, p, tuple(cells))
                    if key in seen:
                        res = 'loop'; break
                    seen.add(key)
                    r = T[(qq, cells[p])]
                    if r is None:
                        return False, 'halting block %s reachable in macro state %d' % (h, s), {}
                    w, dd, qq = r
                    cells[p] = w; p += dd
                if res == 'loop':
                    continue
                x, dd, q2 = res
                s2 = 2 * q2 + (0 if dd == 1 else 1)
                if s2 not in table:
                    return False, 'successor macro state %d missing' % s2, {}
                BL, BH, BR = table[s2]
                if dd == 1:
                    need = ((AL | {x}, BL), (AR, BH), (AR, BR))
                else:
                    need = ((AR | {x}, BR), (AL, BH), (AL, BL))
                for src, dst in need:
                    if not src <= dst:
                        return False, 'language not closed at macro state %d -> %d' % (s, s2), {}
        return True, 'closed: %d macro states, %d blocks in total, start after %d block exits' % (len(table), sum(len(a) for v in table.values() for a in v), k), {'states': len(table)}
    except (KeyError, ValueError, TypeError, IndexError, AttributeError) as ex:
        return False, 'malformed certificate: %s' % (ex,), {}
