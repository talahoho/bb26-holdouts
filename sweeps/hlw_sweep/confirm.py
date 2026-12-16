#!/usr/bin/env python3
"""Confirm every hlw halter (same exact step count) with an engine of a DIFFERENT family: plain C (tools/fast.c) up to PLAIN_MAX
steps, otherwise the block-macro engines (bmm, then tools/acck.cpp).  tools/hl2.cpp is hashlife like hlw, so it is recorded
separately and does not count as independent.
usage: confirm.py results/hits.tsv results/confirmed.tsv [workers]    (resumable: rows already in the output are kept)"""
import os, re, sys, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
PLAIN_MAX = 4e9
tmp = tempfile.mkdtemp()
def build(out, *cmd): subprocess.run(list(cmd) + ['-o', os.path.join(tmp, out)], check=True)

def sh(args, secs):
    try: return subprocess.run(args, capture_output=True, text=True, timeout=secs).stdout
    except subprocess.TimeoutExpired: return ''

def one(row):
    mid, code, steps = row[0], row[1], int(row[2])
    if steps <= PLAIN_MAX:
        f = os.path.join(tmp, 'm_' + mid); open(f, 'w').write(code + '\n')
        m = re.match(r'HALT at step (\d+)', sh([tmp + '/fast', f, str(steps + 10), '-'], 600))
        if m: return [mid, code, str(steps), 'plain' if int(m[1]) == steps else 'MISMATCH plain ' + m[1]]
    for b, ph in ((24, 12), (18, 9), (12, 6), (8, 4)):
        p = sh([tmp + '/bmm', 'run', str(b), str(ph), '1000000000', code], 60).split('\t')
        if len(p) > 2 and p[1] == '1': return [mid, code, str(steps), 'bmm b=%d' % b if int(p[2]) == steps else 'MISMATCH bmm ' + p[2]]
    for b, ph in ((8, 0), (-6, 0), (12, 6), (16, 8)):
        m = re.search(r'status=(\d+) steps=(\d+)', sh([tmp + '/acck', code, str(b), str(ph), '60', '0'], 90))
        if m and m[1] == '1': return [mid, code, str(steps), 'acck b=%d' % b if int(m[2]) == steps else 'MISMATCH acck ' + m[2]]
    m = re.search(r'status=(\d+) steps=(\d+)', sh([tmp + '/hl2', code, '120'], 200))
    if m and m[1] == '1': return [mid, code, str(steps), 'hashlife-only hl2' if int(m[2]) == steps else 'MISMATCH hl2 ' + m[2]]
    return [mid, code, str(steps), 'unconfirmed']

if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]; workers = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    build('fast', 'gcc', '-O2', ROOT + '/tools/fast.c')
    for n, s in (('bmm', '/sweeps/bmm_sweep/src/bmm.cpp'), ('acck', '/tools/acck.cpp'), ('hl2', '/tools/hl2.cpp')):
        build(n, 'g++', '-O3', '-march=native', '-w', ROOT + s)
    done = {}
    if os.path.exists(dst):
        done = {p[0]: p for p in (l.split('\t') for l in open(dst).read().splitlines()[1:])}
    todo = [r for r in (l.split('\t') for l in open(src).read().splitlines()[1:]) if r[0] not in done]
    def save():
        with open(dst + '.tmp', 'w') as f:
            f.write('machine_id\tmachine_code\tsteps\tconfirmed_by\n')
            for r in sorted(done.values(), key=lambda p: int(p[0])): f.write('\t'.join(r) + '\n')
        os.rename(dst + '.tmp', dst)
    with ThreadPoolExecutor(workers) as ex:
        for i, r in enumerate(ex.map(one, todo)):
            done[r[0]] = r
            if i % 20 == 19: save()
    save()
    V = [p[3] for p in done.values()]
    print('%d halters: independent %d, hashlife-only %d, unconfirmed %d, MISMATCH %d' % (len(V),
          sum(v.split()[0] in ('plain', 'bmm', 'acck') for v in V), sum(v.startswith('hashlife') for v in V),
          V.count('unconfirmed'), sum(v.startswith('MISMATCH') for v in V)))
