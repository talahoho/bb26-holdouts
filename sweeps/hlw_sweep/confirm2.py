#!/usr/bin/env python3
"""Second confirmation pass for the long hlw halters that confirm.py (plain C / one bmm-acck-hl2 ladder) did not reach in time.
Pilot (20 random long halters, 33 settings, 10 s each): hl3 (tools/hl3.cpp, generalised hashlife with free leaf size B and branching r)
confirmed 19/20 with several (B,r); bmm failed on all but 2 at every block size 6..28, acck on 4, Cascade on 2.
usage: confirm2.py rest.tsv out.tsv MODE [workers]     rows: id code steps calls; MODE = hl3 | indep
  hl3   : tools/hl3.cpp with (B,r) = (2,4), (3,2), (1,2), (4,2), 60 s each: different code and tree shape from hlw, but still hashlife
          (recorded as 'hl3 B=.. r=..', the same family as hlw, not independent)
  indep : engines of other families, short budgets: acck b=-6, acck b=20, Cascade 10x10 / 16x16, bmm b=16/24 (recorded by name)
Every line is appended as soon as it is finished (resumable: ids already in the output file are skipped).  Exact step count must match."""
import os, re, sys, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
tmp = tempfile.mkdtemp()
def build(out, src, *fl): subprocess.run(['g++', '-O2', '-o', os.path.join(tmp, out), os.path.join(ROOT, src)] + list(fl), check=True)
def sh(args, secs):
    try: return subprocess.run(args, capture_output=True, text=True, timeout=secs).stdout
    except subprocess.TimeoutExpired: return ''
def res(out): 
    m = re.search(r'status=(\d+) steps=(\d+)', out); return (m[1], int(m[2])) if m else None
def one(row, mode):
    mid, code, steps = row[0], row[1], int(row[2])
    if mode == 'hl3':
        for B, r in ((2, 4), (3, 2), (1, 2), (4, 2)):
            x = res(sh([tmp + '/hl3', code, '60', '24', str(B), str(r)], 70))
            if x and x[0] == '1': return [mid, code, str(steps), 'hl3 B=%d r=%d' % (B, r) if x[1] == steps else 'MISMATCH hl3 %d' % x[1]]
    else:
        for name, cmd, to in (('acck b=-6', [tmp + '/acck', code, '-6', '0', '30', '0'], 40), ('casc 10x10', [tmp + '/casc', code, '10', '10', '15'], 25),
                              ('casc 16x16', [tmp + '/casc', code, '16', '16', '15'], 25), ('acck b=20', [tmp + '/acck', code, '20', '10', '30', '0'], 40)):
            x = res(sh(cmd, to))
            if x and x[0] == '1': return [mid, code, str(steps), name if x[1] == steps else 'MISMATCH %s %d' % (name, x[1])]
        for b in (16, 24):
            p = sh([tmp + '/bmm', 'run', str(b), str(b // 2), '2000000000', code], 20).split('\t')
            if len(p) > 2 and p[1] == '1': return [mid, code, str(steps), 'bmm b=%d' % b if int(p[2]) == steps else 'MISMATCH bmm ' + p[2]]
    return [mid, code, str(steps), 'NONE']
def main():
    inp, outp, mode = sys.argv[1:4]; w = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    rows = [l.rstrip('\n').split('\t') for l in open(inp) if l.strip()]
    done = {l.split('\t')[0] for l in open(outp)} if os.path.exists(outp) else set()
    build('hl3', 'tools/hl3.cpp'); build('acck', 'tools/acck.cpp'); build('casc', 'tools/casc.cpp')
    build('bmm', 'sweeps/bmm_sweep/src/bmm.cpp')
    with open(outp, 'a') as f, ThreadPoolExecutor(w) as ex:
        futs = [ex.submit(one, r, mode) for r in rows if r[0] not in done]
        for fu in as_completed(futs):
            f.write('\t'.join(fu.result()) + '\n'); f.flush()
main()
