"""accel_k: k-symbol block-macro engine with phase alignment, exact non-halt proofs and longitudinal (polynomial) extrapolation.
Source: tools/acck.cpp (a re-derivation for any alphabet of the 'mac/phase' and 'lgedge/lgroll' ideas of the PROJECT_CONTEXT_3 accelerator study; acc3.c itself is 2-symbol only).
Results: HALT_REPORTED (exact step count, no jump involved), HALT_EXTRAPOLATED (a verified polynomial jump was used: count unverified),
CLAIMED_NONHALT (exact reasoning inside the engine, but NO independent checker, hence a claim: inner block loop below the exact
bound Q*b*K^b, run-away over blank tape, exact repeat of an edge configuration), INCONCLUSIVE / TIMEOUT.  Never a proof."""
import os, subprocess, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
VERSION = 'accelk-1'
SRC = os.path.join(ROOT, 'tools', 'acck.cpp'); BIN = os.path.join(ROOT, '.cache', 'acck')

def ensure():
    if os.path.exists(BIN) and os.path.getmtime(BIN) >= os.path.getmtime(SRC): return BIN
    os.makedirs(os.path.dirname(BIN), exist_ok=True)
    subprocess.run(['g++', '-O2', '-w', '-o', BIN, SRC], check=True, capture_output=True)
    return BIN

def decide(string, b=6, phase=0, secs=10, fit=1, **kw):
    try: exe = ensure()
    except Exception as e: return {'result': 'ERROR', 'reason': 'compile: ' + str(e)[:80]}
    try:
        out = subprocess.run([exe, string, str(b), str(phase), str(secs), str(fit)], capture_output=True, text=True, timeout=secs + 60).stdout
    except Exception as e: return {'result': 'ERROR', 'reason': type(e).__name__}
    m = re.search(r'RES (.*)', out)
    if not m: return {'result': 'ERROR', 'reason': 'no RES line'}
    d = dict(kv.split('=', 1) for kv in m.group(1).split() if '=' in kv); d['why'] = m.group(1).split('why=')[-1]
    st = int(d['status']); r = {'b': b, 'phase': phase, 'steps': d['steps'], 'log10_steps': float(d['log']), 'jumps': int(d['jumps']), 'verified': int(d['verified']), 'fitdeg': int(d['fitdeg']), 'fitp': int(d['fitp'])}
    r['result'] = {1: 'HALT_REPORTED', 7: 'HALT_EXTRAPOLATED', 2: 'CLAIMED_NONHALT', 0: 'TIMEOUT', 8: 'INCONCLUSIVE', 9: 'INCONCLUSIVE', 4: 'ERROR'}.get(st, 'ERROR')
    if st == 2: r['reason'] = d['why']
    return r
