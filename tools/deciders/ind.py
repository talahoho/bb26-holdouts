"""Search side of the inductive accelerator: builds tools/ind/ind.cpp once and runs it on one machine.
The certificate it writes is judged only by ind_check.py."""
import os, subprocess, tempfile

VERSION = 'ind-1'
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'ind')


def build():
    exe = os.path.join(tempfile.gettempdir(), 'bb26_ind')
    srcs = [os.path.join(SRC, f) for f in ('ind.cpp', 'num.h')]
    if not os.path.exists(exe) or os.path.getmtime(exe) < max(map(os.path.getmtime, srcs)):
        subprocess.check_call(['g++', '-O3', '-march=native', '-std=c++17', '-o', exe + '.tmp', srcs[0], '-lgmp'])
        os.replace(exe + '.tmp', exe)
    return exe


def decide(string, blocks='1,2,3,4', macro=30000, rounds=200000000, secs=0.25, deep=20, **_):
    with tempfile.TemporaryDirectory() as d:
        cmd = [build(), 'batch', '-certdir', d, '-b', blocks, '-m', str(macro), '-e', str(rounds), '-t', str(secs), '-d', str(deep)]
        p = subprocess.run(cmd, input='m %s\n' % string, capture_output=True, text=True, timeout=deep + 60 + 40 * secs)
        verdict = p.stdout.split('\t')[2] if p.stdout.count('\t') > 2 else 'ERROR'
        path = os.path.join(d, 'm.cert')
        cert = {'kind': 'ind', 'text': open(path).read()} if os.path.exists(path) else None
    return {'result': 'PROVED_NONHALT' if verdict == 'NONHALT' and cert else 'INCONCLUSIVE', 'halts': verdict == 'HALT',
            'cert': cert, 'line': p.stdout.strip()}
