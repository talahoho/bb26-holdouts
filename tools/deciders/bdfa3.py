"""Wrapper around the C++ engine sweeps/bdfa3_sweep/bdfa3.cpp (block-DFA closure whose tags store a head register).  Certificates are built by the engine and
accepted only by blockdfa_mem_check.py.  Ladder line: key=value settings (sweeps/bdfa3_sweep/README.md)."""
import json, os, subprocess, tempfile
VERSION = 'bdfa3-1'
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'sweeps', 'bdfa3_sweep', 'bdfa3.cpp')
_bin = None


def binary():
    global _bin
    if _bin is None:
        out = os.path.join(tempfile.mkdtemp(prefix='bdfa3-'), 'bdfa3')
        subprocess.run(['g++', '-O2', '-std=c++17', '-o', out, SRC], check=True)
        _bin = out
    return _bin


def decide(string, rung):
    """dict(result=PROVED_NONHALT|NOT_PROVED, cert=...)."""
    with tempfile.NamedTemporaryFile('w', suffix='.rung') as f:
        f.write(rung + '\n'); f.flush()
        out = subprocess.run([binary(), f.name, '--cert'], input='x %s\n' % string, capture_output=True, text=True, check=True).stdout
    for line in out.split('\n'):
        if line.startswith('CERT '):
            return {'result': 'PROVED_NONHALT', 'cert': json.loads(line.split(' ', 2)[2]), 'rung': rung}
    return {'result': 'NOT_PROVED', 'rung': rung}
