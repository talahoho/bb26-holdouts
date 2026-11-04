"""Bouncer decider for k-symbol machines: infers a family S(n) of tape descriptions from the real trajectory and returns an
induction certificate that bouncer_check.py verifies.  A failure proves nothing.

Idea.  Many holdout machines sweep back and forth over a tape that is, apart from a few literal cells, made of long PERIODIC
REGIONS u^e, v^f, ...; every sweep the exponents grow by a fixed amount (so the width grows like sqrt(t)).  Such a machine is
decided by induction on the sweep number n:
    S(n) = "head at the left edge in state q, tape = literal words and blocks w_i repeated a_i*n + b_i times"
    S(n) reaches S(n+1), proved symbolically by a chain rule that crosses a whole block in one move (see bouncer_check.py).
Search (no proof here, the checker proves everything):
  1. simulate; at every moment the head arrives at the leftmost cell visited so far (a left-edge event) record state, step count
     and the tape from the head to the right end;
  2. for strides j = 1, 2, 3, 4, 6: take every j-th event; cut each recorded tape into literal cells and maximal periodic runs
     (period <= maxp, >= minc copies); find the longest recent window of samples with the same structure and exponents that grow
     affinely (a_i >= 0);
  3. build S(n) from the window, ask the checker; do the same for the mirror-image machine.
ABILITY NOTICE (measured 2026-11-03, docs/DECIDERS.md "Bouncer decider"): sound, but it proves 0 of the 501 list machines (budgets 300,000 and
1,500,000 steps, mirror tried).  It decides only simple bouncers (one growing block, literal ends) and every such machine tried was already
decided by n-gram CPS.  It does NOT decide the sqrt-width holdouts 500006, 500010, 500016, 500022: their growing blocks contain inner transfer loops
that the chain rule cannot cross.  "No proof" from this decider says nothing about a machine.  A stronger engine is item D1 in MIGRATION.md.
usage: python3 tools/deciders/bouncer.py <machine string | id> [--budget STEPS] [--cert FILE]
"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import tm
import bouncer_check
VERSION = 'bouncer-1'


def _mirror(s):
    return s.translate(str.maketrans('LR', 'RL'))


def events(string, max_steps, keep=400, cap=40000):
    """Simulate; return (list of events, halted step or None).  Event = (step, state, head symbol, right content)."""
    T = tm.parse(string)
    N = 2 * cap + 4
    tape = bytearray(N)
    off = cap
    pos = off; q = 0; lo = hi = pos
    ev = []
    trans = [[None] * 6 for _ in range(2)]
    for (s_, v), r in T.items():
        trans[s_][v] = r
    for t in range(1, max_steps + 1):
        a = tape[pos]
        r = trans[q][a]
        if r is None:
            return ev, t - 1
        tape[pos] = r[0]; q = r[2]
        if r[1] == 1:
            pos += 1
            if pos > hi:
                hi = pos
                if hi >= N - 2: break
        else:
            if pos <= lo:
                lo = pos - 1 if pos - 1 < lo else lo
                pos -= 1
                if pos < lo: lo = pos
                if lo <= 1: break
                ev.append((t, q, tape[pos], bytes(tape[pos + 1:hi + 1]).rstrip(b'\x00')))
                if len(ev) > 4 * keep: del ev[:len(ev) - keep]
                continue
            pos -= 1
    return ev, None


def segment(cells, maxp=12, minc=3):
    """Cut a cell list into literal cells (ints) and maximal periodic runs ((word, copies)).  Greedy from the left."""
    n = len(cells); items = []; i = 0
    while i < n:
        best = None
        for p in range(1, maxp + 1):
            if i + p * minc > n: break
            j = i
            while j + p < n and cells[j] == cells[j + p]: j += 1
            ext = j + p - i
            if ext >= p * minc and (best is None or ext > best[0]):
                best = (ext, p)
        if best is None:
            items.append(cells[i]); i += 1
        else:
            ext, p = best; k = ext // p
            items.append((tuple(cells[i:i + p]), k)); i += k * p
    return items


def _shape(items):
    return tuple(x if isinstance(x, int) else x[0] for x in items)


def _candidates(evs, strides=(1, 2, 3, 4, 6, 8, 12, 24), maxp=12, minc=3, window_min=6, back=60):
    for j in strides:
        samp = evs[::-1][::j][::-1]
        if len(samp) < window_min + 2: continue
        segs = []
        shp = None; lin = None
        # walk back from the newest sample while the structure stays the same and exponents are affine
        for k in range(len(samp) - 1, max(-1, len(samp) - 1 - back), -1):
            it = segment(list(samp[k][3]), maxp, minc)
            sh = _shape(it)
            if shp is None:
                shp = sh
            elif sh != shp:
                break
            segs.append((k, it))
            if len(segs) >= 4:
                # exponent differences must be constant over the window collected so far
                ex = [[x[1] for x in s if not isinstance(x, int)] for _, s in segs]
                d0 = [ex[0][i] - ex[1][i] for i in range(len(ex[0]))]
                if any(ex[m][i] - ex[m + 1][i] != d0[i] for m in range(len(ex) - 1) for i in range(len(ex[0]))) or any(d < 0 for d in d0):
                    segs.pop(); break
        if len(segs) < window_min: continue
        segs.reverse()                                                    # oldest first
        ex = [[x[1] for x in s if not isinstance(x, int)] for _, s in segs]
        a = [ex[1][i] - ex[0][i] for i in range(len(ex[0]))]
        if not any(a): continue
        yield j, samp, segs, a, ex


def build(samp, segs, a, ex, n0_off):
    """S(n) with n counted from the oldest sample of the window; base case at window index n0_off."""
    k0 = segs[0][0]
    it0 = segs[0][1]
    R = []; pi = 0
    for x in it0:
        if isinstance(x, int):
            R.append(x)
        else:
            R.append({'w': list(x[0]), 'a': a[pi], 'b': ex[0][pi]}); pi += 1
    base = samp[k0 + n0_off]
    return {'kind': 'bouncer', 'mirror': False, 'n0': n0_off, 'T0': base[0], 'q': base[1], 'h': base[2], 'L': [], 'R': R}


def decide(string, budget=300_000, maxp=12, minc=3, secs=30.0):
    """Return dict(result, ...).  result: PROVED_NONHALT | NO_BOUNCER_FOUND | HALTS (the machine halts within the budget)."""
    t0 = time.time()
    out = {'result': 'NO_BOUNCER_FOUND', 'budget': budget, 'tried': 0, 'secs': 0.0}
    for mirror in (False, True):
        s = _mirror(string) if mirror else string
        evs, halted = events(s, budget)
        if halted is not None:
            out['result'] = 'HALTS'; out['halted_at'] = halted; out['secs'] = round(time.time() - t0, 3)
            return out
        if len(evs) < 12: continue
        for j, samp, segs, a, ex in _candidates(evs, maxp=maxp, minc=minc):
            for n0 in (0, 2, 4, 8, 16):
                if n0 >= len(segs) - 2: continue
                cert = build(samp, segs, a, ex, n0)
                cert['mirror'] = mirror
                out['tried'] += 1
                ok, msg, st = bouncer_check.check(string, cert)
                if ok:
                    out.update({'result': 'PROVED_NONHALT', 'cert': cert, 'stride': j, 'mirror': mirror, 'check_msg': msg})
                    out['secs'] = round(time.time() - t0, 3)
                    return out
            if time.time() - t0 > secs: break
        if time.time() - t0 > secs: break
    out['secs'] = round(time.time() - t0, 3)
    return out


def main():
    import argparse, json
    ap = argparse.ArgumentParser()
    ap.add_argument('machine'); ap.add_argument('--budget', type=int, default=300_000); ap.add_argument('--cert')
    a = ap.parse_args()
    s = a.machine
    if s.isdigit(): s = tm.from_list(int(s))
    r = decide(tm.validate(s), a.budget)
    cert = r.pop('cert', None)
    print(r)
    if cert and a.cert: json.dump(cert, open(a.cert, 'w'))


if __name__ == '__main__':
    main()
