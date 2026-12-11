#!/usr/bin/env python3
"""Second confirmation pass for halters that hl2 could not reach in 120 s: tools/acck.cpp (a separate macro-engine implementation)
with several block sizes / phases, 90 s each; the halter counts as confirmed when acck reports status 1 with the same exact steps.
usage: confirm2.py results/confirmed.tsv   (rewrites the file, adding column acck)"""
import os, re, sys, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
tmp = tempfile.mkdtemp(); subprocess.run(['g++', '-O3', '-march=native', '-w', '-o', tmp + '/acck', ROOT + '/tools/acck.cpp'], check=True)
CFGS = [(8, 0), (12, 6), (16, 8), (-6, 0), (6, 3), (10, 5)]
def one(p):
    if p[3] == 'ok' or p[4] == 'ok': return p + ['-']
    for b, ph in CFGS:
        o = subprocess.run([tmp + '/acck', p[1], str(b), str(ph), '90', '0'], capture_output=True, text=True).stdout
        m = re.search(r'status=(\d+) steps=(\d+)', o)
        if m and m.group(1) == '1' and int(m.group(2)) == int(p[2]): return p + ['ok b=%d ph=%d' % (b, ph)]
    return p + ['no']
if __name__ == '__main__':
    f = sys.argv[1]; L = [l.split('\t')[:5] for l in open(f).read().splitlines()[1:]]
    with ThreadPoolExecutor(2) as ex: R = list(ex.map(one, L))
    with open(f, 'w') as o:
        o.write('machine_id\tmachine_code\tsteps\thashlife_hl2\tplain_c\tacck\n')
        for r in R: o.write('\t'.join(r) + '\n')
    bad = [r[0] for r in R if r[3] != 'ok' and r[4] != 'ok' and r[5] == 'no']
    print(len(R), 'halters; unconfirmed:', bad)
