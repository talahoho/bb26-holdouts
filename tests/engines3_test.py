"""Tests for the stage 2q engines: tools/hl2.cpp (unbounded hashlife) and tools/casc.cpp (Cascade, windowed memo).
Fast group (about 40 s): Cascade is step-exact against the plain simulator (state, head, tape) for symmetric and asymmetric windows, a mismatched
pair is detected (negative control), hl2 reproduces the 500026 halting count in several (level, offset) configurations, every timed-out hl2 run
reports a lower bound below the halting step, and a non-halting holdout is never reported as halted.
Slow group: hl2 reproduces the four halters found in stage 2q (the plain-C confirmations were done once at registration, see machines/<id>/result.json)."""
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, '..', 'tools')
sys.path.insert(0, TOOLS)
import tm, profile


def _build():
    d = os.path.join(profile.CACHE, 'bin3')
    os.makedirs(d, exist_ok=True)
    out = {}
    for name, cc, src in (('hl2', 'g++', 'hl2.cpp'), ('casc', 'g++', 'casc.cpp'), ('plaink', 'gcc', 'plaink.c')):
        exe = os.path.join(d, name)
        s = os.path.join(TOOLS, src)
        if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(s):
            subprocess.run([cc, '-O2', '-o', exe, s], check=True)
        out[name] = exe
    return out


def _res(text):
    m = re.search(r'RES status=(\d+) steps=(\d+)', text)
    return (int(m.group(1)), int(m.group(2))) if m else (None, None)


def _dump(text):
    m = re.search(r'DUMP (state=\w head_rel=-?\d+ tape=\d*)', text)
    return m.group(1) if m else None


def engines3_tests(check):
    B = _build()
    run = lambda a, t=120: subprocess.run(a, capture_output=True, text=True, timeout=t).stdout
    # ---- Cascade: step-exact against plain at N steps ----
    N = 2000000
    bad = []
    n = 0
    for mid in (500003, 500064, 500316, 500048):
        s = tm.from_list(mid)
        ref = _dump(run([B['plaink'], s, str(N)]))
        for kl, kr in ((3, 3), (6, 6), (2, 7), (7, 2)):
            o = run([B['casc'], s, str(kl), str(kr), '60', str(N), '1'])
            st, steps = _res(o)
            n += 1
            if st != 0 or steps != N or _dump(o) != ref:
                bad.append((mid, kl, kr, st, steps))
    check('casc: %d runs (4 machines x symmetric and asymmetric windows) are step-exact against the plain simulator at 2e6 steps (state, head, tape)' % n, not bad, str(bad[:5]))
    ref_other = _dump(run([B['plaink'], tm.from_list(500064), str(N)]))
    o = run([B['casc'], tm.from_list(500003), '6', '6', '60', str(N), '1'])
    check('casc negative control: the dump of 500003 differs from the plain dump of 500064', _dump(o) != ref_other and _dump(o) is not None)
    # ---- hl2: exact halting counts, lower bounds ----
    s26 = tm.from_list(500026)
    H26 = 398807144
    got = []
    for l0, ph in ((12, 40000), (8, 1000), (16, 60001), (14, 21845)):
        st, steps = _res(run([B['hl2'], s26, '60', '25', '0', '0', str(ph), str(l0)]))
        got.append((l0, ph, st, steps))
    check('hl2: 500026 halts after exactly 398,807,144 steps in 4 (level, offset) configurations', all(st == 1 and steps == H26 for _, _, st, steps in got), str(got))
    viol = []
    for l0, ph in ((12, 40000), (8, 1000), (16, 60001)):
        for secs in ('0.05', '0.2'):
            st, steps = _res(run([B['hl2'], s26, secs, '25', '0', '0', str(ph), str(l0)]))
            if st == 1 and steps != H26 or st != 1 and steps >= H26:
                viol.append((l0, ph, secs, st, steps))
    check('hl2: timed-out runs on 500026 report a lower bound below the halting step; halts agree', not viol, str(viol))
    st, steps = _res(run([B['hl2'], tm.from_list(500316), '1', '25', '0', '0', '40000', '12']))
    check('hl2: the non-halting holdout 500316 is not reported as halted in 1 s', st != 1)
    st, steps = _res(run([B['casc'], s26, '8', '8', '60']))
    check('casc: 500026 halts after exactly 398,807,144 steps (k=8)', st == 1 and steps == H26, str((st, steps)))
    st, steps = _res(run([B['casc'], s26, '14', '14', '60']))
    check('casc: 500026 halts after exactly 398,807,144 steps with a 29-cell window (beyond the old 64-bit key limit)', st == 1 and steps == H26, str((st, steps)))
    m = re.search(r'RES status=(\d+)', run([B['casc'], s26, '32', '32', '60']))
    check('casc: a window of more than 63 cells is refused (status 4)', bool(m) and int(m.group(1)) == 4)


def engines3_slow(check):
    B = _build()
    run = lambda a, t=300: subprocess.run(a, capture_output=True, text=True, timeout=t).stdout
    for mid, l0, ph, steps in ((500308, 12, 40000, 137438988332), (500342, 12, 40000, 2791790408479), (500362, 12, 40000, 962389045738), (500234, 12, 40000, 1780607461378)):
        st, got = _res(run([B['hl2'], tm.from_list(mid), '120', '25', '0', '0', str(ph), str(l0)]))
        check('%d: hl2 (level %d, offset %d) halts after exactly %s steps' % (mid, l0, ph, format(steps, ',')), st == 1 and got == steps, str((st, got)))
    st, got = _res(run([B['casc'], tm.from_list(500308), '10', '10', '300'], 400))
    check('500308: Cascade (k=10) halts after exactly 137,438,988,332 steps (independent algorithm)', st == 1 and got == 137438988332, str((st, got)))
