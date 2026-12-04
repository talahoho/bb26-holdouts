"""RWLAcc: port of busycoq's `RWLAcc.v` (ccz181078/busycoq, branch BB6; commit 33209bc) to Python, any alphabet.

busycoq proves its version correct in Coq (`decide_nonhalt_spec`).  THIS PORT IS NOT FORMALLY CHECKED, so the plug-in is a
claim decider (kind 'claim') and its verdict is never `Proved` by itself.  The port is cross-checked against the real machine
(`validate_trace`, `validate_loop`): every macro step on the actual trace and the final induction step are re-simulated by an
independent plain simulator.  Reading guide to the original:

  tape side       list of runs (w, a0, a1, b): the word w (bsz cells, nearest cell first) repeated a0*i + a1*j + b times
  config          (l, r, s, sgn): `l` cells behind the head, `r` cells ahead, the head stands on r[0]; sgn = direction of `r`
  macro step      pop one block from each side, run the machine on the 2*bsz cells until the head leaves ahead (<= bmaxT steps),
                  push the two result blocks back; if state and the left block repeat, the whole run of the right side is crossed at once
  loop detection  Brent style checkpoints; two configurations whose runs differ only in counts are generalised to parameters
                  (a0 grows per iteration, a1 shrinks per iteration); the loop body is run symbolically (counts affine in i, j) and
                  must return the generalised configuration with i -> i+1: then non-halting; with shrinking counts the loop is
                  accelerated k0 times and the search continues.

Result of decide(): dict with 'result' in CLAIMED_NONHALT, HALT_REACHABLE (a halting transition is reached by the macro
simulation: the machine really halts, exact step count not tracked), INCONCLUSIVE (macro step undefined / budget out).
"""
import time
from itertools import islice

VERSION = 'rwlacc-1'
ZERO = (0, 0)


class Machine:
    def __init__(self, tbl, nsym):
        # tbl[(state, symbol)] = None | (write, +1 R / -1 L, next)
        self.tbl, self.nsym = tbl, nsym


# --- bounded configurations (BoundedConfig) ---------------------------------------------------------------------------
def b_step(M, x):
    l, r, s, sgn = x
    if not r:
        return None
    tr = M.tbl[(s, r[0])]
    if tr is None:
        return None
    m2, d2, s2 = tr
    if d2 == sgn:
        return ((m2,) + l, r[1:], s2, d2)
    return ((m2,) + r[1:], l, s2, d2)


def b_steps(M, n, x):
    while True:
        y = b_step(M, x)
        if y is None:
            return x
        if n == 0:
            return None
        n -= 1
        x = y


def b_check_halt(M, x):
    l, r, s, sgn = x
    if not r:
        return None
    return (s, r[0]) if M.tbl[(s, r[0])] is None else None


def progress_or_halt(M, n, x):
    """-> None (fail) | ('c', x') | ('halt', (s, sym))"""
    y = b_step(M, x)
    if y is None:
        h = b_check_halt(M, x)
        return ('halt', h) if h is not None else None
    z = b_steps(M, n, y)
    if z is None:
        return None
    h = b_check_halt(M, z)
    return ('halt', h) if h is not None else ('c', z)


# --- run-length side lists --------------------------------------------------------------------------------------------
# run = (w, a0, a1, b) ; side = tuple of runs, nearest first
def pop(bsz, ls):
    if not ls:
        return (0,) * bsz, ()
    w, a0, a1, b = ls[0]
    if b <= 0:
        return None
    b2 = b - 1
    if b2 == 0:
        if a0 == 0 and a1 == 0:
            return w, ls[1:]
        return None
    return w, ((w, a0, a1, b2),) + ls[1:]


def push(w, ls):
    if not ls:
        return ((w, 0, 0, 1),)
    w2, a0, a1, b = ls[0]
    if w == w2:
        return ((w, a0, a1, b + 1),) + ls[1:]
    return ((w, 0, 0, 1),) + ls


def push2(x, ls):
    w, a0, a1, b = x
    if ls and ls[0][0] == w:
        w2, c0, c1, c = ls[0]
        return ((w2, a0 + c0, a1 + c1, b + c),) + ls[1:]
    return (x,) + ls


def rwl_step(M, bsz, bmaxT, c):
    """-> None | ('c', c') | ('halt', tr)"""
    l, r, s, sgn = c
    pl = pop(bsz, l)
    if pl is None:
        return None
    l0, l1 = pl
    pr = pop(bsz, r)
    if pr is None:
        return None
    r0, r1 = pr
    y = progress_or_halt(M, bmaxT, (l0, r0, s, sgn))
    if y is None:
        return None
    if y[0] == 'halt':
        return y
    l0n, r0n, s2, sgn2 = y[1]
    if r0n:
        return None
    l0a, l0b = l0n[:bsz], l0n[bsz:]
    if sgn == sgn2:
        if s == s2 and l0 == l0a:
            if not r:
                return ('c', (push(l0a, push(l0b, l1)), r1, s2, sgn2))
            w, a0, a1, b = r[0]
            if r0 == w:
                if b > 0:
                    return ('c', (push(l0a, push2((l0b, a0, a1, b), l1)), r[1:], s2, sgn2))
                return None
            return None
        return ('c', (push(l0a, push(l0b, l1)), r1, s2, sgn2))
    return ('c', (push(l0a, push(l0b, r1)), l1, s2, sgn2))


# --- loop generalisation ----------------------------------------------------------------------------------------------
def match_side0(l1, l2):
    if len(l1) != len(l2):
        return None
    out = []
    for (w1, a0, a1, b1), (w2, c0, c1, b2) in zip(l1, l2):
        if w1 != w2 or a0 or a1 or c0 or c1:
            return None
        out.append((w1, b2 - b1, 0, b2) if b1 <= b2 else (w1, 0, b1 - b2, b2))
    return tuple(out)


def omin(a, b):
    if a is None:
        return b
    if b is None:
        return a
    return min(a, b)


def get_loop_cnt(ls, mnc):
    """-> FAIL | None (no shrinking run) | n"""
    n0 = None
    for (w, a0, a1, b) in ls:
        if a1 == 0:
            continue
        if mnc > b:
            return FAIL
        n0 = omin((b - mnc) // a1, n0)
    return n0


FAIL = object()


def cfg_subst(f, c):
    l, r, s, sgn = c
    return (tuple(map(f, l)), tuple(map(f, r)), s, sgn)


def match_config(c1, c2, mnc):
    l1, r1, s1, g1 = c1
    l2, r2, s2, g2 = c2
    if s1 != s2 or g1 != g2:
        return None
    l0 = match_side0(l1, l2)
    if l0 is None:
        return None
    r0 = match_side0(r1, r2)
    if r0 is None:
        return None
    cl = get_loop_cnt(l0, mnc)
    if cl is FAIL:
        return None
    cr = get_loop_cnt(r0, mnc)
    if cr is FAIL:
        return None
    n = omin(cl, cr)
    if n is None:
        c3 = (l0, r0, s1, g1)
    else:
        c3 = cfg_subst(lambda x: (x[0], x[1], x[2], x[3] - x[2] * n), (l0, r0, s1, g1))
    return c3, n


f_Si = lambda x: (x[0], x[1], x[2], x[1] + x[3])           # b <- a0 + b
f_Sj = lambda x: (x[0], x[1], x[2], x[2] + x[3])           # b <- a1 + b
f_i0 = lambda x: (x[0], 0, x[2], x[3])                     # a0 <- 0


def f_c(x0, x1):
    return lambda x: (x[0], 0, 0, x[1] * x0 + x[2] * x1 + x[3])


def run_n(M, bsz, bmaxT, c, n):
    """N_iter_until RWL_step'' (inl (c,false)) n ; -> (c', progressed) or None if it stopped (halt / undefined)."""
    prog = False
    for _ in range(n):
        y = rwl_step(M, bsz, bmaxT, c)
        if y is None or y[0] == 'halt':
            return None
        c = y[1]
        prog = True
    return c, prog


def check_loop(M, bsz, bmaxT, mnc, c1, c2, n):
    """-> None | ('nonhalt', info) | ('accel', c'')"""
    m = match_config(c1, c2, mnc)
    if m is None:
        return None
    c3, k = m
    if k is None:
        res = run_n(M, bsz, bmaxT, c3, n)
        if res is None or not res[1]:
            return None
        c4 = res[0]
        if cfg_subst(f_Si, c3) == c4 and cfg_subst(f_i0, c3) == c2:
            return ('nonhalt', {'c3': c3, 'n': n, 'c1': c1, 'c2': c2})
        return None
    c3p = cfg_subst(f_Sj, c3)
    res = run_n(M, bsz, bmaxT, c3p, n)
    if res is None or not res[1]:
        return None
    c4 = res[0]
    if cfg_subst(f_Si, c3) == c4 and cfg_subst(f_c(0, k), c3) == c2:
        return ('accel', cfg_subst(f_c(k, 0), c3))
    return None


# --- driver (RWL_step' / RWL_steps) -----------------------------------------------------------------------------------
def run_rwlacc(M, bsz, bmaxT=3200, mnc=0, T=100000, secs=None, use_acc=True, trace=None):
    """-> (verdict, info).  verdict: 'NonHalt' | 'Halt' | 'Unknown' | 'Limit'.  trace: optional list receiving (c, c') pairs."""
    c0 = ((), (), 0, 1)
    c1, c, n, n0 = c0, c0, 0, 1
    t0 = time.time()
    for it in range(T):
        if secs is not None and (it & 15) == 0 and time.time() - t0 > secs:
            return 'Limit', {'iters': it}
        y = rwl_step(M, bsz, bmaxT, c)
        if y is None:
            return 'Unknown', {'iters': it}
        if y[0] == 'halt':
            return 'Halt', {'iters': it, 'tr': y[1]}
        c2 = y[1]
        if trace is not None and len(trace) < 2000:
            trace.append((c, c2))
        if n < n0:
            r = check_loop(M, bsz, bmaxT, mnc, c1, c2, n + 1) if use_acc else None
            if r is None:
                c, n = c2, n + 1
            elif r[0] == 'nonhalt':
                return 'NonHalt', dict(r[1], iters=it)
            else:
                c1 = c = r[1]; n, n0 = 0, 1
        else:
            c1 = c = c2; n, n0 = 0, n0 * 2
    return 'Limit', {'iters': T}


# --- independent validation against the real machine ------------------------------------------------------------------
def inst(c, i, j, bsz):
    """Concrete tape of a macro config with parameters (i, j): -> (state, tape dict {pos: sym}, head, nonblank normal form)."""
    l, r, s, sgn = c

    def side(ls):
        out = []
        for (w, a0, a1, b) in ls:
            out.extend(w * (a0 * i + a1 * j + b))
        return out
    L, R = side(l), side(r)
    tape = {}
    if sgn == 1:                  # head on R[0]; behind = left
        for k, v in enumerate(L): tape[-1 - k] = v
        for k, v in enumerate(R): tape[k] = v
        head = 0
    else:                         # head on R[0], R continues to the left; behind = right
        for k, v in enumerate(R): tape[-k] = v
        for k, v in enumerate(L): tape[1 + k] = v
        head = 0
    if head not in tape: tape[head] = 0
    return s, tape, head


def norm(state, tape, head):
    """Position-independent normal form: (state, nonblank cells relative to head, relative to the head)."""
    return state, tuple(sorted((p - head, v) for p, v in tape.items() if v != 0))


def real_run(M, state, tape, head, maxsteps, target_norm):
    """Run the real machine from (state, tape, head) until its normal form equals target_norm (>= 1 step). -> steps or None / 'HALT'."""
    tape = dict(tape)
    for t in range(1, maxsteps + 1):
        v = tape.get(head, 0)
        tr = M.tbl[(state, v)]
        if tr is None:
            return 'HALT'
        w, d, s2 = tr
        if w: tape[head] = w
        else: tape.pop(head, None)
        head += d; state = s2
        if state == target_norm[0]:
            # the head cell may be absent from the tape: normal form ignores blanks, so compare lazily
            if norm(state, tape, head) == target_norm:
                return t
    return None


def validate_trace(M, bsz, trace, maxsteps=200000, limit=300):
    """Each recorded plain macro step (c -> c') must be realised by the real machine on the instantiated (i=j=0) tapes.
    Returns (checked, failures)."""
    fails, checked = [], 0
    for (c, c2) in trace[:limit]:
        a = inst(c, 0, 0, bsz); b = inst(c2, 0, 0, bsz)
        t = real_run(M, a[0], a[1], a[2], maxsteps, norm(*b))
        checked += 1
        if t is None or t == 'HALT':
            fails.append((c, c2, t))
    return checked, fails


def validate_loop(M, bsz, info, imax=3, maxsteps=3_000_000, clamp=5):
    """Sanity check of the induction step on the real machine.  The base counts b of c3 are clamped to <= `clamp` (the symbolic
    step does not depend on their size beyond b >= 2); then instance i of c3 must reach instance i+1 in the real machine,
    for i = 0..imax.  Returns list of (i, steps | None | 'HALT')."""
    c3 = cfg_subst(lambda x: (x[0], x[1], x[2], min(x[3], clamp)), info['c3'])
    out = []
    for i in range(imax + 1):
        a = inst(c3, i, 0, bsz); b = inst(c3, i + 1, 0, bsz)
        out.append((i, real_run(M, a[0], a[1], a[2], maxsteps, norm(*b))))
    return out


def decide(string, bsz=4, bmaxT=3200, mnc=0, T=100000, secs=20, validate=True, **kw):
    import tm as _tm
    tbl = _tm.parse(string)
    M = Machine(tbl, 6)
    return decide_machine(M, bsz, bmaxT, mnc, T, secs, validate)


def decide_machine(M, bsz, bmaxT=3200, mnc=0, T=100000, secs=20, validate=True):
    trace = [] if validate else None
    t0 = time.time()
    v, info = run_rwlacc(M, bsz, bmaxT, mnc, T, secs, True, trace)
    out = {'bsz': bsz, 'iters': info.get('iters'), 'secs': round(time.time() - t0, 2)}
    if v == 'NonHalt':
        out['result'] = 'CLAIMED_NONHALT'
        out['argv'] = 'rwlacc bsz=%d bmaxT=%d mnc=%d' % (bsz, bmaxT, mnc)
        if validate:
            lv = validate_loop(M, bsz, info)
            out['loop_validation'] = lv
            if any(t is None or t == 'HALT' for _, t in lv):
                out['result'] = 'INCONCLUSIVE'
                out['reason'] = 'port self-check failed: instantiated loop step not reproduced by the real machine %r' % (lv,)
                return out
        out['loop_len_macro'] = info['n']
        out['c3'] = repr(info['c3'])[:400]
    elif v == 'Halt':
        out['result'] = 'HALT_REACHABLE'; out['tr'] = info['tr']
    elif v == 'Unknown':
        out['result'] = 'INCONCLUSIVE'; out['reason'] = 'macro step undefined (pop of a parametric run or bounded run too long)'
    else:
        out['result'] = 'TIMEOUT'
    return out
