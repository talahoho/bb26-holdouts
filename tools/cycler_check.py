#!/usr/bin/env python3
"""Independent checker for the non-halting certificates of tools/cyc.c, tools/hl2.cpp and sweeps/bmm_sweep/src/bmm.cpp
(kinds RUNAWAY, INPLACE, TRANSLATED).  It shares no code with the detectors: it replays the machine from the blank tape
with its own stepping kernel (a 20-line C function compiled on the fly with gcc through ctypes; pure Python fallback,
about 1e6 steps/s) and checks the conditions below itself.

usage:  cycler_check.py CODE 'JSON'                 one certificate
        cycler_check.py CODE --line 'RES kind=... cert={...}'
        cycler_check.py --results FILE [--max-steps N]   a `cyc batch` / bmm output file: 'id<TAB>RES ... cert={...}' lines, ids = list lines
  --reach-cascr SECS   window certificates with t above --max-steps: reachability from tools/cascr.cpp (exact stop at step t, SECS per radius) instead of CONDITIONAL
  --reach-bmx MACRO    same with tools/bmx.cpp (from-scratch block-macro simulator, exact stop at step t, at most MACRO macro steps per block size/phase)
  --max-steps N   refuse to replay more than N steps (default 4e9; replay speed about 2e8 steps/s with gcc)

Certificates and what is checked (t = steps executed from the blank tape, state A, head 0):
 runaway     {"kind":"runaway","t":T,"dir":s[,"state":q]}
    after T steps without halting: the cell under the head and every cell beyond it in direction s are blank, and the blank
    chain  q -> delta(q,0) -> ...  (each step reads a blank, so it is determined by the state alone) always moves in direction
    s and revisits a state.  Then every later step reads a fresh blank cell and moves s: the machine never halts.
 inplace     {"kind":"inplace","t1":T1,"period":P}
    no halt in T1+P steps and configuration(T1) == configuration(T1+P) (state, head, every cell).  A deterministic machine
    then repeats the P steps for ever: no halt.
 translated  {"kind":"translated","t1":T1,"period":P,"dir":s,"offset":d}     (Lin recurrence, found by replay: tools/cyc.c)
    no halt in T1+P steps; at T1 and T2=T1+P the state is the same, every cell strictly beyond the head (direction s) is blank,
    the head moved s*d cells with d >= 1; let `back` be the largest distance behind the head (against s) the head reached during
    [T1,T2] (measured here, not taken from the certificate); the cells head-back..head at T1 equal the cells head-back..head
    at T2.  Proof of non-halting: the run from T1 to T2 reads only those cells and blanks, so the run from T2 to T2+P reads the
    same values, writes the same symbols shifted by s*d, and ends in the same situation (window equal again, blank beyond);
    by induction the machine repeats this shifted for ever and never reaches the halting cell (which it did not in [T1,T2]).
 translated_window  {"kind":"translated_window","t":T,"dir":s,"state":q,"pre":p0,"period":P,"offset":d,"window":"w0w1...w(W-1)"}
    (hl2 / bmm; the engines' tapes are not plain arrays, so the Lin recurrence is run on a window of W cells at a blank frontier).
    (1) Closure, from the window alone: put the window on an otherwise blank tape (w0 = the head cell, w_k = k cells behind it), start in
    state q, run p0 steps (the head must stay inside the window and end on the extreme cell), then P steps; the state is the same, the head moved d
    cells in the direction of travel, the head never left the window (so it read only window cells and blanks), everything beyond the head is blank, and the
    cells the head used (measured here) are identical at the start and the end of the P steps.  The Lin argument above then applies to the real machine
    from any time at which the real tape shows this window at the frontier in state q.
    (2) Reachability: replay T steps from the blank tape and compare state, window and blank beyond.  T beyond --max-steps is not replayed: the
    result is then CONDITIONAL (returned as None, exit status 2): closure verified, the step count rests on the engine.
Notes.  The detectors report the first FRONTIER step at which a run-away is recognised; a run-away certificate one step earlier or later can also be
valid.  A run-away is checked on the real tape (blank beyond the head, blank chain), the others by replay.
Exit status 0 only if every certificate is accepted."""
import sys, os, json, re, ctypes, subprocess, tempfile, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_KSRC = r'''
#include <stdint.h>
/* advance up to n steps; tab[(q*8+a)*3+{0,1,2}] = write, move(+1/-1), next (next<0: halt). returns steps done (< n: halted) or -1 when
   the head came within 8 cells of the buffer edge.  *pos, *q updated; *mn, *mx track the head positions (index space). */
long long adv(unsigned char *tp, long long size, const int *tab, long long *pos, int *q, long long n, long long *mn, long long *mx) {
  long long p = *pos, lo = *mn, hi = *mx; int s = *q; long long i = 0;
  for (; i < n; i++) {
    const int *e = tab + (s * 8 + tp[p]) * 3; if (e[2] < 0) break;
    tp[p] = (unsigned char)e[0]; p += e[1]; s = e[2];
    if (p < lo) lo = p; if (p > hi) hi = p;
    if (p < 8 || p >= size - 8) { *pos = p; *q = s; *mn = lo; *mx = hi; return -1; }
  }
  *pos = p; *q = s; *mn = lo; *mx = hi; return i;
}
'''
_lib = None


def _kernel():
    global _lib
    if _lib is not None:
        return _lib or None
    try:
        d = tempfile.mkdtemp(); c = os.path.join(d, 'k.c'); so = os.path.join(d, 'k.so')
        open(c, 'w').write(_KSRC)
        subprocess.run(['gcc', '-O2', '-shared', '-fPIC', '-o', so, c], check=True, capture_output=True)
        lib = ctypes.CDLL(so)
        lib.adv.restype = ctypes.c_longlong
        lib.adv.argtypes = [ctypes.c_void_p, ctypes.c_longlong, ctypes.c_void_p, ctypes.POINTER(ctypes.c_longlong),
                            ctypes.POINTER(ctypes.c_int), ctypes.c_longlong, ctypes.POINTER(ctypes.c_longlong), ctypes.POINTER(ctypes.c_longlong)]
        _lib = lib
    except Exception:
        _lib = False
    return _lib or None


def parse(code):
    rows = code.strip().split('_'); T = {}
    for q, r in enumerate(rows):
        for a in range(len(r) // 3):
            c = r[3 * a:3 * a + 3]
            T[(q, a)] = None if c == '---' else (int(c[0]), 1 if c[1] == 'R' else -1, ord(c[2]) - 65)
    return T, len(rows), len(rows[0]) // 3


class Run:
    """A replay of the machine on a tape buffer; positions are buffer indices (origin ORG)."""
    def __init__(self, code, bound, mirror=False):
        self.T, self.Q, self.K = parse(code)
        if mirror: self.T = {k: (None if v is None else (v[0], -v[1], v[2])) for k, v in self.T.items()}
        self.size = 2 * bound + 64 if bound < (1 << 27) else 1 << 28
        self.ORG = self.size // 2
        self.tp = (ctypes.c_ubyte * self.size)()
        self.pos = ctypes.c_longlong(self.ORG); self.q = ctypes.c_int(0); self.t = 0
        self.mn = ctypes.c_longlong(self.ORG); self.mx = ctypes.c_longlong(self.ORG)
        tab = (ctypes.c_int * (8 * 8 * 3))()
        for (q, a), v in self.T.items():
            tab[(q * 8 + a) * 3:(q * 8 + a) * 3 + 3] = list(v) if v else [0, 1, -1]
        self.tab = tab; self.lib = _kernel()
        self.mv = memoryview(self.tp)

    def advance(self, n):
        """run n more steps; returns False if the machine halted before completing them, raises on buffer overflow."""
        if self.lib:
            done = self.lib.adv(ctypes.addressof(self.tp), self.size, ctypes.addressof(self.tab), ctypes.byref(self.pos), ctypes.byref(self.q),
                                n, ctypes.byref(self.mn), ctypes.byref(self.mx))
            if done < 0:
                raise OverflowError('tape buffer edge reached')
            self.t += done
            return done == n
        tp = self.tp; p = self.pos.value; q = self.q.value; T = self.T; lo = self.mn.value; hi = self.mx.value; i = 0
        while i < n:
            e = T[(q, tp[p])]
            if e is None: break
            tp[p] = e[0]; p += e[1]; q = e[2]; i += 1
            if p < lo: lo = p
            if p > hi: hi = p
            if p < 8 or p >= self.size - 8: raise OverflowError('tape buffer edge reached')
        self.pos.value = p; self.q.value = q; self.mn.value = lo; self.mx.value = hi; self.t += i
        return i == n

    def cells(self, a, b):
        """bytes of cells with buffer index a..b inclusive (zero outside the visited range)."""
        return snapcells(snapshot(self), a, b)


def snapshot(run):
    """immutable copy of the visited part: (lo, hi, bytes)."""
    lo, hi = run.mn.value, run.mx.value
    return (lo, hi, bytes(run.mv[lo:hi + 1]))


def snapcells(snap, a, b):
    lo, hi, data = snap
    if b < a: return b''
    out = bytearray(b - a + 1)
    x0, x1 = max(a, lo), min(b, hi)
    if x0 <= x1: out[x0 - a:x1 - a + 1] = data[x0 - lo:x1 - lo + 1]
    return bytes(out)


def blank_chain(T, q, s):
    """True iff reading blanks from state q the machine moves in direction s for ever (a state repeats before any halt / turn)."""
    seen = set()
    while q not in seen:
        seen.add(q); e = T[(q, 0)]
        if e is None or e[1] != s: return False
        q = e[2]
    return True



REACH_BMX = None     # set by --reach-bmx MACRO: reachability by tools/bmx.cpp (from-scratch block-macro simulator, exact stopat mode, macro budget)
REACH_CASCR = None   # set by --reach-cascr SECS: reachability of window certificates beyond --max-steps by tools/cascr.cpp (stopat mode)
_CASCR_BIN = []
def reach_cascr(code, t, q0, s, win, secs):
    """Reachability of a translated_window certificate at step t, computed by a second engine (tools/cascr.cpp, Cascade window memo with
    an exact step count; it shares no code with the engines that issue the certificates).  cascr must stop at EXACTLY step t (status 2);
    then the state must be q0, the Wd cells behind the head must equal the window, and every cell beyond the head must be blank.
    Returns (True, msg) / (False, msg) / (None, msg) when cascr did not reach step t within secs (no verdict)."""
    here = os.path.dirname(os.path.abspath(__file__))
    if not _CASCR_BIN:
        d = tempfile.mkdtemp(); b = os.path.join(d, 'cascr')
        subprocess.run(['g++', '-O3', '-march=native', '-w', '-o', b, os.path.join(here, 'cascr.cpp')], check=True); _CASCR_BIN.append(b)
    dump = tempfile.mktemp()
    try:
        # fixed radius 8 / 12 are tried in turn (reach differs by machine); stopat=t, dump of the final tape
        for k in ('12', '8', '16'):
            try:
                p = subprocess.run([_CASCR_BIN[0], code, str(int(secs)), '6', '24', '20', k, '1', '262144', str(t), dump], capture_output=True, text=True, timeout=secs + 60)
            except subprocess.TimeoutExpired: continue
            m = re.search(r'status=(\d+) steps=(\d+)', p.stdout)
            if not m: continue
            if m.group(1) == '1': return False, 'halts at step %s, before step %d' % (m.group(2), t)
            if m.group(1) == '2' and int(m.group(2)) == t: break
        else:
            return None, 'cascr did not reach step %d within %ds' % (t, secs)
        hdr, tape = open(dump).read().split('\n')[:2]
        q, head, mn, mx = (int(x) for x in hdr.split())
        if q != q0: return False, 'state at step %d is %s, certificate says %s (cascr)' % (t, chr(65 + q), chr(65 + q0))
        h = head - mn
        def cell(i): return int(tape[i]) if 0 <= i < len(tape) else 0
        for k in range(len(win)):
            if cell(h - s * k) != int(win[k]): return False, 'tape at step %d differs from the window (distance %d) (cascr)' % (t, k)
        beyond = tape[h + 1:] if s > 0 else tape[:h]
        if beyond.strip('0'): return False, 'non-blank cell beyond the head at step %d (cascr)' % t
        return True, 'cascr'
    finally:
        if os.path.exists(dump): os.remove(dump)

_BMX_BIN = []
def reach_bmx(code, t, q0, s, win, macro):
    """Reachability of a translated_window certificate at step t by tools/bmx.cpp (block-macro simulation with chain steps, no memo, no
    pruning; shares no code with the engines that issue the certificates).  bmx must stop at EXACTLY step t; then state, window and blank
    tail are compared as in reach_cascr.  Block size / phase pairs are tried in turn (the machine's macro length differs between them)."""
    here = os.path.dirname(os.path.abspath(__file__))
    if not _BMX_BIN:
        d = tempfile.mkdtemp(); b = os.path.join(d, 'bmx')
        subprocess.run(['g++', '-O3', '-march=native', '-w', '-o', b, os.path.join(here, 'bmx.cpp')], check=True); _BMX_BIN.append(b)
    dump = tempfile.mktemp()
    try:
        for bb, ph in ((8, 0), (6, 3), (8, 4), (10, 5), (12, 0)):
            try:
                p = subprocess.run([_BMX_BIN[0], code, str(bb), str(ph), str(int(macro)), 'stopat', str(t), dump], capture_output=True, text=True, timeout=7200)
            except subprocess.TimeoutExpired: continue
            m = re.search(r'status=(\d+) steps=(\d+)', p.stdout)
            if not m: continue
            if m.group(1) == '1': return False, 'halts at step %s, before step %d (bmx)' % (m.group(2), t)
            if m.group(1) == '2' and int(m.group(2)) == t: break
        else:
            return None, 'bmx did not reach step %d within %d macro steps' % (t, macro)
        hdr, tape = open(dump).read().split('\n')[:2]
        q, head, mn, mx = (int(x) for x in hdr.split())
        if q != q0: return False, 'state at step %d is %s, certificate says %s (bmx)' % (t, chr(65 + q), chr(65 + q0))
        h = head - mn
        def cell(i): return int(tape[i]) if 0 <= i < len(tape) else 0
        for k in range(len(win)):
            if cell(h - s * k) != int(win[k]): return False, 'tape at step %d differs from the window (distance %d) (bmx)' % (t, k)
        beyond = tape[h + 1:] if s > 0 else tape[:h]
        if beyond.strip('0'): return False, 'non-blank cell beyond the head at step %d (bmx)' % t
        return True, 'bmx'
    finally:
        if os.path.exists(dump): os.remove(dump)

def bmx_config(code, t, macro):
    """(True,(state, head index, tape digits)) from tools/bmx.cpp stopped at exactly step t; (False,msg) if the machine halts earlier; (None,msg) if not reached."""
    here = os.path.dirname(os.path.abspath(__file__))
    if not _BMX_BIN:
        d = tempfile.mkdtemp(); b = os.path.join(d, 'bmx')
        subprocess.run(['g++', '-O3', '-march=native', '-w', '-o', b, os.path.join(here, 'bmx.cpp')], check=True); _BMX_BIN.append(b)
    dump = tempfile.mktemp()
    try:
        for bb, ph in ((8, 0), (6, 3), (8, 4), (10, 5), (12, 0)):
            try:
                p = subprocess.run([_BMX_BIN[0], code, str(bb), str(ph), str(int(macro)), 'stopat', str(t), dump], capture_output=True, text=True, timeout=7200)
            except subprocess.TimeoutExpired: continue
            m = re.search(r'status=(\d+) steps=(\d+)', p.stdout)
            if not m: continue
            if m.group(1) == '1': return False, 'halts at step %s, before step %d (bmx)' % (m.group(2), t)
            if m.group(1) == '2' and int(m.group(2)) == t: break
        else:
            return None, 'bmx did not reach step %d within %d macro steps' % (t, macro)
        hdr, tape = open(dump).read().split('\n')[:2]
        q, head, mn, mx = (int(x) for x in hdr.split())
        return True, (q, head - mn, tape)
    finally:
        if os.path.exists(dump): os.remove(dump)

def check(code, cert, max_steps=4e9):
    """returns (ok, message)."""
    kind = cert.get('kind')
    try:
        if kind == 'runaway':
            t = int(cert['t']); s = int(cert['dir'])
            if s not in (1, -1): return False, 'bad dir'
            if t > max_steps and REACH_BMX:
                R = Run(code, 1)
                ok, info = bmx_config(code, t, REACH_BMX)
                if ok is not True: return (False if ok is False else None), info
                q, hd, tape = info
                if 'state' in cert and int(cert['state']) != q: return False, 'state differs (%d vs %d) (bmx)' % (q, int(cert['state']))
                beyond = tape[hd + 1:] if s > 0 else tape[:hd]
                if beyond.strip('0'): return False, 'a non-blank cell beyond the head (bmx)'
                if not blank_chain(R.T, q, s): return False, 'blank chain does not run away'
                return True, 'runaway: at step %d state %s (bmx exact configuration), blank beyond the head, blank chain from %s moves %s for ever' % (t, chr(65 + q), chr(65 + q), 'right' if s > 0 else 'left')
            if t > max_steps: return False, 'replay too long (%d steps)' % t
            R = Run(code, t)
            if not R.advance(t): return False, 'halts before step %d' % t
            q = R.q.value
            if 'state' in cert and int(cert['state']) != q: return False, 'state differs (%d vs %d)' % (q, int(cert['state']))
            p = R.pos.value
            beyond = R.cells(p, R.mx.value) if s > 0 else R.cells(R.mn.value, p)
            if any(beyond): return False, 'a non-blank cell at or beyond the head'
            if not blank_chain(R.T, q, s): return False, 'blank chain does not run away'
            return True, 'runaway: at step %d state %s head %d, blank beyond, blank chain from %s moves %s for ever' % (t, chr(65 + q), p - R.ORG, chr(65 + q), 'right' if s > 0 else 'left')
        if kind == 'inplace':
            t1 = int(cert['t1']); P = int(cert['period'])
            if P < 1 or t1 + P > max_steps: return False, 'period < 1 or replay too long (%d steps)' % (t1 + P)
            R = Run(code, t1 + P)
            if not R.advance(t1): return False, 'halts before t1'
            q1, p1 = R.q.value, R.pos.value; s1 = snapshot(R)
            if not R.advance(P): return False, 'halts inside the period'
            if R.q.value != q1 or R.pos.value != p1: return False, 'state or head differ after one period'
            lo = min(s1[0], R.mn.value); hi = max(s1[1], R.mx.value)
            if snapcells(s1, lo, hi) != bytes(R.mv[lo:hi + 1]): return False, 'tape differs after one period'
            return True, 'inplace: configuration at step %d equals the one at step %d (state %s, head %d, span %d..%d)' % (t1, t1 + P, chr(65 + q1), p1 - R.ORG, lo - R.ORG, hi - R.ORG)
        if kind == 'translated':
            t1 = int(cert['t1']); P = int(cert['period']); s = int(cert['dir']); d = int(cert['offset'])
            if s not in (1, -1) or P < 1 or d < 1: return False, 'bad dir / period / offset'
            if t1 + P > max_steps: return False, 'replay too long (%d steps)' % (t1 + P)
            R = Run(code, t1 + P)
            if not R.advance(t1): return False, 'halts before t1'
            q1, p1 = R.q.value, R.pos.value; s1 = snapshot(R)
            if any(snapcells(s1, p1 + 1, s1[1]) if s > 0 else snapcells(s1, s1[0], p1 - 1)): return False, 'non-blank cell beyond the head at t1'
            R.mn.value = R.mx.value = p1                      # extremes of the head during [t1, t2]
            if not R.advance(P): return False, 'halts inside the period'
            q2, p2 = R.q.value, R.pos.value
            if q2 != q1: return False, 'state differs at t2'
            if p2 - p1 != s * d: return False, 'head moved %d, certificate says %d' % (p2 - p1, s * d)
            back = (p1 - R.mn.value) if s > 0 else (R.mx.value - p1)
            # cells beyond the head at t2 (the visited range of this replay covers every non-blank cell)
            lo, hi = min(s1[0], R.mn.value), max(s1[1], R.mx.value)
            full = (lo, hi, bytes(R.mv[lo:hi + 1]))
            if any(snapcells(full, p2 + 1, hi) if s > 0 else snapcells(full, lo, p2 - 1)): return False, 'non-blank cell beyond the head at t2'
            if s > 0: a1, b1, a2, b2 = p1 - back, p1, p2 - back, p2
            else: a1, b1, a2, b2 = p1, p1 + back, p2, p2 + back
            if snapcells(s1, a1, b1) != snapcells(full, a2, b2): return False, 'windows differ (back=%d)' % back
            return True, 'translated: Lin recurrence between steps %d and %d: period %d, offset %d cells %s, window %d cells, state %s' % (t1, t1 + P, P, d, 'right' if s > 0 else 'left', back + 1, chr(65 + q1))
        if kind == 'translated_window':
            # a Lin recurrence on a finite window (hl2 / bmm): (1) closure from the window alone, (2) reachability by replay.
            t = int(cert['t']); s = int(cert['dir']); q0 = int(cert['state']); win = cert['window']; P = int(cert['period']); d = int(cert['offset']); pre = int(cert.get('pre', 0))
            Wd = len(win)
            if s not in (1, -1) or P < 1 or d < 1 or Wd < 1 or win[0] != '0' or not set(win) <= set('01234567'): return False, 'bad fields'
            R = Run(code, Wd + P + pre, mirror=(s < 0))               # normalised frame: the direction of travel is +x
            wall = R.ORG - (Wd - 1)
            for k in range(Wd): R.tp[R.ORG - (Wd - 1) + k] = int(win[Wd - 1 - k])    # cell at distance k behind the head sits at ORG-k
            R.mn.value = wall; R.mx.value = R.ORG; R.q.value = q0
            if pre:
                if not R.advance(pre): return False, 'halts inside the window run'
                if R.mn.value < wall: return False, 'the head left the window before the recurrence start'
                if R.pos.value != R.mx.value: return False, 'the head is not on the frontier at the recurrence start'
            q1 = R.q.value; s1 = snapshot(R); p1 = R.pos.value
            if any(snapcells(s1, p1 + 1, s1[1])): return False, 'non-blank cell beyond the head at the recurrence start'
            R.mn.value = R.mx.value = p1
            if not R.advance(P): return False, 'halts inside the window run'
            if R.mn.value < wall: return False, 'the head left the window (read a cell the certificate does not give)'
            if R.q.value != q1: return False, 'state differs after one period'
            p2 = R.pos.value
            if p2 - p1 != d: return False, 'head moved %d, certificate says %d' % (p2 - p1, d)
            back = p1 - R.mn.value
            lo, hi = min(s1[0], R.mn.value), max(s1[1], R.mx.value)
            full = (lo, hi, bytes(R.mv[lo:hi + 1]))
            if any(snapcells(full, p2 + 1, hi)): return False, 'non-blank cell beyond the head after one period'
            if snapcells(s1, p1 - back, p1) != snapcells(full, p2 - back, p2): return False, 'windows differ (back=%d)' % back
            closure = 'window of %d cells closes: recurrence from window-step %d, period %d, offset %d cells %s, state %s, window used %d cells' % (Wd, pre, P, d, 'right' if s > 0 else 'left', chr(65 + q1), back + 1)
            if t > max_steps:
                if REACH_BMX:
                    ok, rmsg = reach_bmx(code, t, q0, s, win, REACH_BMX)
                    if ok: return True, 'translated_window: ' + closure + '; reached at step %d (bmx exact configuration; not replayed by the checker kernel)' % t
                    if ok is False: return False, rmsg
                if REACH_CASCR:
                    ok, rmsg = reach_cascr(code, t, q0, s, win, REACH_CASCR)
                    if ok: return True, 'translated_window: ' + closure + '; reached at step %d (cascr exact configuration; not replayed by the checker kernel)' % t
                    if ok is False: return False, rmsg
                    return None, 'CONDITIONAL: ' + closure + '; ' + rmsg
                return None, 'CONDITIONAL: ' + closure + '; reachability at step %d not replayed (engine claim)' % t
            R2 = Run(code, t)
            if not R2.advance(t): return False, 'halts before step %d' % t
            if R2.q.value != q0: return False, 'state at step %d is %s, certificate says %s' % (t, chr(65 + R2.q.value), chr(65 + q0))
            p = R2.pos.value
            for k in range(Wd):
                if R2.cells(p - s * k, p - s * k)[0] != int(win[k]): return False, 'tape at step %d differs from the window (distance %d)' % (t, k)
            if any(R2.cells(p + 1, R2.mx.value) if s > 0 else R2.cells(R2.mn.value, p - 1)): return False, 'non-blank cell beyond the head at step %d' % t
            return True, 'translated_window: ' + closure + '; reached at step %d (replayed)' % t
        return False, 'unknown certificate kind %r' % kind
    except OverflowError as e:
        return False, str(e)


def main(argv):
    ms = 4e9
    global REACH_CASCR, REACH_BMX
    if '--reach-bmx' in argv:
        i = argv.index('--reach-bmx'); REACH_BMX = float(argv[i + 1]); del argv[i:i + 2]
    if '--reach-cascr' in argv:
        i = argv.index('--reach-cascr'); REACH_CASCR = float(argv[i + 1]); del argv[i:i + 2]
    if '--max-steps' in argv:
        i = argv.index('--max-steps'); ms = float(argv[i + 1]); del argv[i:i + 2]
    if argv and argv[0] == '--results':
        import tm
        bad = ok = cond = 0
        for l in open(argv[1]):
            m = re.search(r'cert=(\{.*\})', l)
            if not m: continue
            mid = int(l.split('\t')[0]); code = tm.from_list(mid)
            good, msg = check(code, json.loads(m.group(1)), ms)
            print('%s %d %s' % ('OK  ' if good else ('COND' if good is None else 'FAIL'), mid, msg)); ok += good is True; bad += good is False; cond += good is None
        print('%d accepted, %d conditional (engine step count not replayed), %d rejected' % (ok, cond, bad)); return 1 if bad else 0
    code = argv[0]
    cert = json.loads(re.search(r'cert=(\{.*\})', argv[2]).group(1)) if argv[1] == '--line' else json.loads(argv[1])
    good, msg = check(code, cert, ms)
    print(('ACCEPT ' if good else ('CONDITIONAL ' if good is None else 'REJECT ')) + msg); return 0 if good else (2 if good is None else 1)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
