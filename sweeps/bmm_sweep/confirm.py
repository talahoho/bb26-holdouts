#!/usr/bin/env python3
"""Confirm bmm halters with other engines.  Each halter must be reproduced with the same exact step count by
  (a) tools/hl2.cpp, unbounded hashlife (a different engine family, no block size or phase), and
  (b) plain C simulation (tools/fast.c) when the step count is at most PLAIN_MAX.
usage: confirm.py results/hits.tsv results/confirmed.tsv [workers]    (resumable: rows already in the output are kept)"""
import os, re, sys, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PLAIN_MAX = 4e9; HL_SECS = 120
tmp = tempfile.mkdtemp()
subprocess.run(['gcc', '-O2', '-o', tmp + '/fast', ROOT + '/tools/fast.c'], check=True)
subprocess.run(['g++', '-O3', '-march=native', '-w', '-o', tmp + '/hl2', ROOT + '/tools/hl2.cpp'], check=True)

def one(row):
    mid, code, steps = row[0], row[1], int(row[2])
    hl = subprocess.run([tmp + '/hl2', code, str(HL_SECS)], capture_output=True, text=True).stdout
    m = re.search(r'status=(\d+) steps=(\d+)', hl)
    hl_ok = bool(m) and m.group(1) == '1' and int(m.group(2)) == steps
    plain = '-'
    if steps <= PLAIN_MAX:
        f = os.path.join(tmp, 'm_' + mid + '.txt'); open(f, 'w').write(code + '\n')
        o = subprocess.run([tmp + '/fast', f, str(steps + 10), '-'], capture_output=True, text=True).stdout
        m2 = re.match(r'HALT at step (\d+)', o)
        plain = 'ok' if m2 and int(m2.group(1)) == steps else 'FAIL'
    return mid, code, steps, 'ok' if hl_ok else 'no', plain

if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]; workers = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    done = {}
    if os.path.exists(dst):
        for l in open(dst).read().splitlines()[1:]:
            p = l.split('\t'); done[p[0]] = p
    rows = [l.split('\t') for l in open(src).read().splitlines()[1:]]
    todo = [r for r in rows if r[0] not in done]
    with ThreadPoolExecutor(workers) as ex:
        for r in ex.map(one, todo): done[r[0]] = [str(x) for x in r]
    with open(dst, 'w') as f:
        f.write('machine_id\tmachine_code\tsteps\thashlife_hl2\tplain_c\n')
        for r in sorted(done.values(), key=lambda p: int(p[0])): f.write('\t'.join(r) + '\n')
    n = len(done); good = sum(1 for p in done.values() if p[3] == 'ok' and p[4] != 'FAIL')
    print('%d halters, %d confirmed by hl2 with the same step count, plain FAIL: %d' % (n, good, sum(p[4] == 'FAIL' for p in done.values())))
