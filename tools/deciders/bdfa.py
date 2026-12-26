"""Wrapper around the C++ engine sweeps/bdfa_sweep/bdfa.cpp (block-DFA closure with writer-tag generators).  Certificates are built by the engine and
accepted only by blockdfa_tag_check.py.  Ladder line: b,mnc,mod,len1,len2,mncR,modR,len1R,len2R,pm,tag,max_states,max_tuples,mirror"""
import json, os, subprocess, tempfile
VERSION = 'bdfa-1'
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'sweeps', 'bdfa_sweep', 'bdfa.cpp')
_bin = None


def binary():
    global _bin
    if _bin is None:
        out = os.path.join(tempfile.mkdtemp(prefix='bdfa-'), 'bdfa')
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
            c = json.loads(line.split(' ', 2)[2]); r = rung.split(',')
            c.update(kind='blockdfa_tag', mirror=len(r) > 13 and r[13] == '1')
            return {'result': 'PROVED_NONHALT', 'cert': c, 'rung': rung}
    return {'result': 'NOT_PROVED', 'rung': rung}
