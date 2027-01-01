#!/usr/bin/env python3
"""Sweep runner: chunks of machines through 'ind batch', resumable, with a stall watchdog."""
import sys, os, subprocess, select, glob
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__))
inp, out, args = sys.argv[1], sys.argv[2], sys.argv[3:]
os.makedirs(out + '/certs', exist_ok=True)
todo = [l.split() for l in open(inp)]
SIZE = 500

def chunk(k):
    path = f'{out}/chunk{k:04d}.tsv'
    rows = todo[k * SIZE:(k + 1) * SIZE]
    while True:
        done = set()
        if os.path.exists(path):
            data = open(path).read()
            if data and not data.endswith('\n'):
                data = data[:data.rfind('\n') + 1]
                open(path, 'w').write(data)
            done = {l.split('\t')[0] for l in data.splitlines()}
        rest = [r for r in rows if r[0] not in done]
        if not rest:
            return
        p = subprocess.Popen([here + '/ind', 'batch', '-certdir', out + '/certs'] + args, stdin=subprocess.PIPE,
                             stdout=subprocess.PIPE, bufsize=0)
        p.stdin.write(''.join(f'{i} {c}\n' for i, c in rest).encode())
        p.stdin.close()
        buf, n = b'', 0
        with open(path, 'a') as f:
            while True:
                if not select.select([p.stdout], [], [], 200)[0]:
                    p.kill()
                    break
                d = os.read(p.stdout.fileno(), 65536)
                if not d:
                    break
                buf += d
                lines = buf.split(b'\n')
                buf = lines.pop()
                for l in lines:
                    f.write(l.decode() + '\n')
                    n += 1
                f.flush()
        p.wait()
        if n < len(rest):              # stalled or crashed on the next machine: record and go on
            i, c = rest[n]
            with open(path, 'a') as f:
                f.write(f'{i}\t{c}\tUNDECIDED\t-\t{"crash" if p.returncode != -9 else "kill"} rc={p.returncode}\n')

with ThreadPoolExecutor(2) as ex:
    list(ex.map(chunk, range((len(todo) + SIZE - 1) // SIZE)))
print('finished')
