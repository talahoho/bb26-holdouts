#!/usr/bin/env python3
"""Round-based confirmation of the hlw halters not yet confirmed by an independent engine.
usage: confirm3.py in.tsv out.tsv SPEC [workers]      in.tsv rows: machine_id, machine_code, steps, ...  (header lines starting with 'machine_id' skipped)
SPEC (one setting per round, applied to every row):
  plain:T            tools/fast2.c, T seconds cap (halt step must equal the claimed count; the run is cut at the claimed count + 10)
  acck:b:ph:T        tools/acck.cpp  (b may be negative), T seconds
  casc:kL:kR:T       tools/casc.cpp, T seconds
  bmm:b:ph:M:T       sweeps/bmm_sweep/src/bmm.cpp, M macro steps, T seconds wall cap
Every success (exact step count equal to the claim) is appended to out.tsv as  id code steps engine  and the failures to out.tsv.tried
as  id SPEC outcome seconds .  Resumable: ids already in out.tsv are skipped.  A different step count is recorded as MISMATCH (never as success)."""
import os, re, sys, time, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
tmp = tempfile.mkdtemp()
def build(out, src, cc='g++'): subprocess.run([cc, '-O3', '-march=native', '-o', os.path.join(tmp, out), os.path.join(ROOT, src)], check=True)
def sh(args, secs):
    try: return subprocess.run(args, capture_output=True, text=True, timeout=secs).stdout
    except subprocess.TimeoutExpired: return ''
def one(row, spec):
    mid, code, steps = row[0], row[1], int(row[2]); a = spec.split(':'); t0 = time.time(); got = None; ev = a[0]
    if a[0] == 'plain':
        f = os.path.join(tmp, 'm_' + mid); open(f, 'w').write(code + '\n')
        m = re.match(r'HALT at step (\d+)', sh([tmp + '/fast2', f, str(steps + 10)], float(a[1]) + 5)); got = int(m[1]) if m else None
        ev = 'plain(fast2)'
    elif a[0] == 'acck':
        m = re.search(r'status=(\d+) steps=(\d+)', sh([tmp + '/acck', code, a[1], a[2], a[3], '0'], float(a[3]) + 10)); got = int(m[2]) if m and m[1] == '1' else None
        ev = 'acck b=%s ph=%s' % (a[1], a[2])
    elif a[0] == 'casc':
        m = re.search(r'status=(\d+) steps=(\d+)', sh([tmp + '/casc', code, a[1], a[2], a[3]], float(a[3]) + 10)); got = int(m[2]) if m and m[1] == '1' else None
        ev = 'casc %sx%s' % (a[1], a[2])
    elif a[0] == 'bmm':
        p = sh([tmp + '/bmm', 'run', a[1], a[2], a[3], code], float(a[4])).split('\t'); got = int(p[2]) if len(p) > 2 and p[1] == '1' else None
        ev = 'bmm b=%s ph=%s' % (a[1], a[2])
    sec = round(time.time() - t0, 1)
    if got == steps: return [mid, code, str(steps), ev], sec
    return [mid, code, str(steps), 'MISMATCH %s %d' % (ev, got) if got is not None else None], sec
def main():
    inp, outp, spec = sys.argv[1:4]; w = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    rows = [l.rstrip('\n').split('\t') for l in open(inp) if l.strip() and not l.startswith('machine_id')]
    done = {l.split('\t')[0] for l in open(outp)} if os.path.exists(outp) else set()
    build('fast2', 'tools/fast2.c', 'gcc'); build('acck', 'tools/acck.cpp'); build('casc', 'tools/casc.cpp'); build('bmm', 'sweeps/bmm_sweep/src/bmm.cpp')
    with open(outp, 'a') as f, open(outp + '.tried', 'a') as g, ThreadPoolExecutor(w) as ex:
        futs = [ex.submit(one, r, spec) for r in rows if r[0] not in done]
        for fu in as_completed(futs):
            r, sec = fu.result()
            if r[3]: f.write('\t'.join(r) + '\n'); f.flush()
            g.write('%s\t%s\t%s\t%s\n' % (r[0], spec, 'ok' if r[3] and not r[3].startswith('MISMATCH') else (r[3] or 'none'), sec)); g.flush()
main()
