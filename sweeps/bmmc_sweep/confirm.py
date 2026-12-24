#!/usr/bin/env python3
"""Confirm bmmc halters.  Every halter must be
  (1) reproduced by bmmc with the excursion memo OFF (BMC_W=0: the plain bmm macro engine, same block size and phase; same status, exact steps and macro count), and
  (2) reproduced with the same exact step count by an engine of another family: plain simulation (tools/fast2.c, steps <= PLAIN_MAX), else
      acck b=-6 (hashlife-node macro engine), Cascade (tools/casc.cpp), acck b=20, hl3, hl2 -- the first that agrees is recorded.
usage: confirm.py results/hits.tsv results/confirmed.tsv [workers]   (resumable: ids already in the output are skipped; a row is appended when finished)"""
import os, re, sys, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
PLAIN_MAX = 2e10
tmp = tempfile.mkdtemp()
def build(out, src, cc='g++', *fl): subprocess.run([cc, '-O3', '-march=native', '-w', '-o', os.path.join(tmp, out), os.path.join(ROOT, src)] + list(fl), check=True)
def sh(args, secs, env=None):
    try: return subprocess.run(args, capture_output=True, text=True, timeout=secs, env=env).stdout
    except subprocess.TimeoutExpired: return ''
def res(out):
    m = re.search(r'status=(\d+) steps=(\d+)', out); return (m[1], int(m[2])) if m else None
def one(row):
    mid, code, steps, macro = row[0], row[1], int(row[2]), int(row[3])
    # (1) memo off
    env = dict(os.environ, BMC_W='0')
    p = sh([HERE + '/bin/bmmc', 'run', '8', '0', str(macro + 10), code], 600, env).split('\t')
    t1 = 'ok' if len(p) > 4 and p[1] == '1' and int(p[2]) == steps and int(p[4]) == macro else 'FAIL'
    # (2) other family
    t2 = 'NONE'
    if steps <= PLAIN_MAX:
        f = os.path.join(tmp, 'm_' + mid + '.txt'); open(f, 'w').write(code + '\n')
        o = sh([tmp + '/fast2', f, str(steps + 10), '-'], 400)
        m2 = re.match(r'HALT at step (\d+)', o)
        if m2: t2 = 'plain fast2' if int(m2.group(1)) == steps else 'MISMATCH plain %s' % m2.group(1)
    if t2 == 'NONE':
        FULL = os.environ.get('CONFIRM_FULL') == '1'
        ladder = [('acck b=-6', [tmp + '/acck', code, '-6', '0', '30', '0'], 40), ('casc 16x16', [tmp + '/casc', code, '16', '16', '15'], 25),
                  ('acck b=20', [tmp + '/acck', code, '20', '10', '30', '0'], 40)]
        if FULL: ladder = [('acck b=-6', [tmp + '/acck', code, '-6', '0', '120', '0'], 130), ('acck b=20', [tmp + '/acck', code, '20', '10', '120', '0'], 130),
                           ('casc 10x10', [tmp + '/casc', code, '10', '10', '30'], 40), ('hl3 B=2 r=4', [tmp + '/hl3', code, '90', '24', '2', '4'], 100), ('hl2', [tmp + '/hl2', code, '90'], 100)]
        for name, cmd, to in ladder:
            x = res(sh(cmd, to))
            if x and x[0] == '1':
                t2 = name if x[1] == steps else 'MISMATCH %s %d' % (name, x[1]); break
    return [mid, code, str(steps), str(macro), t1, t2]
if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]; workers = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    build('fast2', 'tools/fast2.c', 'gcc'); build('acck', 'tools/acck.cpp'); build('casc', 'tools/casc.cpp'); build('hl3', 'tools/hl3.cpp'); build('hl2', 'tools/hl2.cpp')
    rows = [l.rstrip('\n').split('\t') for l in open(src).read().splitlines()[1:] if l.strip()]
    done = set()
    if os.path.exists(dst):
        done = {l.split('\t')[0] for l in open(dst).read().splitlines()[1:] if os.environ.get('CONFIRM_FULL') != '1' or not l.endswith('\tNONE')}
        if os.environ.get('CONFIRM_FULL') == '1':   # drop the NONE rows so that they are redone with the long ladder
            keep = [l for l in open(dst).read().splitlines() if not l.endswith('\tNONE')]
            open(dst, 'w').write('\n'.join(keep) + '\n')
    else: open(dst, 'w').write('machine_id\tmachine_code\tsteps\tmacro_steps\tbmmc_plain\tother_engine\n')
    todo = [r for r in rows if r[0] not in done]
    with ThreadPoolExecutor(workers) as ex:
        for r in ex.map(one, todo):
            with open(dst, 'a') as f: f.write('\t'.join(r) + '\n')
    R = [l.split('\t') for l in open(dst).read().splitlines()[1:]]
    ok = sum(1 for r in R if r[4] == 'ok' and r[5] not in ('NONE',) and not r[5].startswith('MISMATCH'))
    print('%d halters: %d confirmed by both tiers; plain-bmm FAIL %d; other-engine NONE %d; MISMATCH %d' % (len(R), ok, sum(r[4] != 'ok' for r in R), sum(r[5] == 'NONE' for r in R), sum('MISMATCH' in r[5] for r in R)))
