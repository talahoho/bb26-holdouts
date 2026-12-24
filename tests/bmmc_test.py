"""bmmc sweep engine and the bmx verifier: bmmc (memo on) equals bmmc without memo, equals bmx at other block sizes; known halters incl. 299234;
cycle certificates of the sweep are accepted by tools/cycler_check.py with the bmx exact-configuration path, and corrupted ones are rejected."""
import os, sys, re, json, gzip, csv, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(ROOT, 'tools'))


def bmmc_tests(check):
    import cycler_check as cc
    d = tempfile.mkdtemp()
    subprocess.run(['g++', '-O3', '-march=native', '-w', '-o', d + '/bmx', os.path.join(ROOT, 'tools', 'bmx.cpp')], check=True)
    subprocess.run(['g++', '-O3', '-march=native', '-w', '-o', d + '/bmmc', os.path.join(ROOT, 'sweeps', 'bmmc_sweep', 'src', 'bmmc.cpp')], check=True)
    R = os.path.join(ROOT, 'sweeps', 'bmmc_sweep', 'results')
    hits = [l.rstrip('\n').split('\t') for l in open(os.path.join(R, 'hits.tsv'))][1:]
    env = dict(os.environ, BMC_W='3', BMC_EMAX='2048', BMC_FROM='1048576', BMC_PRUNE_AT='1048576', BMC_PRUNE_CNT='5000')
    byid = {h[0]: h for h in hits}
    # 1. memo-on bmmc reproduces the recorded halts; bmx at another block size / phase agrees on exact steps (20 spread over the list + 299234)
    sel = hits[::150][:21] + [byid['299234']]
    bad = []
    for h in sel:
        o = subprocess.run([d + '/bmmc', 'run', '8', '0', '400000000', h[1]], capture_output=True, text=True, env=env).stdout
        f = o.split('\t')
        if not (len(f) > 2 and f[1] == '1' and f[2] == h[2]): bad.append(('bmmc', h[0], o[:80]))
        o = subprocess.run([d + '/bmx', h[1], '8', '4', str(int(h[3]) * 4 + 1000)], capture_output=True, text=True).stdout
        m = re.search(r'status=1 steps=(\d+)', o)
        if not (m and m.group(1) == h[2]): bad.append(('bmx', h[0], o[:80]))
    check('bmmc: %d recorded halters reproduced exactly by bmmc (memo on) and by bmx (b=8, phase 4)' % len(sel), not bad, str(bad[:3]))
    h = byid['299234']
    o = subprocess.run([d + '/bmx', h[1], '6', '3', '900000000'], capture_output=True, text=True).stdout
    check('bmx: 299234 halts at 14,824,162,199,562,910 steps (b=6 phase 3)', 'status=1 steps=14824162199562910 ' in o, o)
    # 2. negative control for bmx: a non-halting machine is not reported as halting; stopat gives exact step counts against plain replay
    cyc = [l.rstrip('\n').split('\t') for l in open(os.path.join(ROOT, 'data', 'bmmc_cycle_certificates.tsv'))][1:]
    mid, code, cert = cyc[0][0], cyc[0][1], cyc[0][2]
    o = subprocess.run([d + '/bmx', code, '8', '0', '50000000'], capture_output=True, text=True).stdout
    check('bmx: a proved non-halting machine does not halt within the budget', 'status=0 ' in o, o)
    # 3. stopat vs plain replay on a small stop count
    ok = True
    def trim(q, head, tape):
        nz = [k for k, ch in enumerate(tape) if ch != '0']
        lo = min(nz + [head]); hi = max(nz + [head]); return (q, head - lo, tape[lo:hi + 1])
    for T in (1000, 123457, 5000003):
        dump = d + '/dump'
        subprocess.run([d + '/bmx', code, '8', '0', '50000000', 'stopat', str(T), dump], capture_output=True)
        hdr, tape = open(dump).read().split('\n')[:2]
        q, head, mn, mx = (int(x) for x in hdr.split())
        Rr = cc.Run(code, T); Rr.advance(T)
        full = ''.join(str(c) for c in Rr.cells(Rr.mn.value, Rr.mx.value))
        if trim(q, head - mn, tape) != trim(Rr.q.value, Rr.pos.value - Rr.mn.value, full): ok = False
    check('bmx: stopat configuration equals the plain replay (state and tape) at 3 step counts', ok)
    # 4. every certificate of the sweep accepted with the bmx reachability path; corrupted ones rejected
    cc.REACH_BMX = 1.5e9
    rej = []; n = 0
    for mid, code, cert in cyc:
        c = json.loads(cert); n += 1
        if not cc.check(code, c, 1)[0]: rej.append(mid)
    check('bmmc: all %d cycle certificates accepted by cycler_check (--reach-bmx)' % n, not rej and n == 34, str(rej))
    mid, code, cert = [r for r in cyc if r[0] == '369139'][0]; c = json.loads(cert)
    b1 = dict(c, t=c['t'] + 1); b2 = dict(c, state=1 - c['state']); b3 = dict(c, window=('5' if c['window'][40] != '5' else '4').join([c['window'][:40], c['window'][41:]]))
    check('bmmc: corrupted certificates rejected (t+1, wrong state, changed window cell)', not any(cc.check(code, x, 1)[0] for x in (b1, b2, b3)))
