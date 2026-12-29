"""bdfa4 ladder sweep over every undecided machine: one setting (ladder.txt, first proof wins).  Checkpointed and restartable.
usage: python3 sweep.py run [workers] [--limit N]   process all pending chunks (re-run the same command after any stop)
       python3 sweep.py status
       python3 sweep.py collect                     write results/proofs.tsv (id, machine, rung, states, transitions) once every chunk is done
State: results/manifest.json freezes input, ladder, engine source and chunk size; results/chunks/NNNN.tsv appears (atomic rename) only when complete."""
import gzip, hashlib, json, os, random, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, 'results'); C = os.path.join(R, 'chunks')
CHUNK, SEED = 1000, 20261229
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()


def setup():
    os.makedirs(C, exist_ok=True)
    mf = os.path.join(R, 'manifest.json')
    now = {'ladder': sha(H + '/ladder.txt'), 'engine': sha(H + '/bdfa4.cpp'), 'chunk': CHUNK, 'seed': SEED}
    snap = os.path.join(R, 'input.txt.gz')          # frozen copy: the live list changes when results are added
    if not os.path.exists(mf):
        with open(snap, 'wb') as f:
            f.write(gzip.compress(gzip.open(H + '/../../data/undecided_current.txt.gz', 'rb').read(), mtime=0))
        now['input'] = sha(snap)
        json.dump(now, open(mf, 'w'), indent=1)
    old = json.load(open(mf))
    now['input'] = sha(snap)
    if old != now:
        sys.exit('manifest mismatch: ladder, engine or input changed since the sweep started')
    L = [l for l in gzip.open(snap, 'rt').read().split('\n') if l]
    random.Random(SEED).shuffle(L)
    return [L[i:i + CHUNK] for i in range(0, len(L), CHUNK)]


def path(i):
    return os.path.join(C, '%04d.tsv' % i)


def chunk(i, lines):
    t = time.time()
    p = subprocess.run([H + '/bdfa4', H + '/ladder.txt'], input='\n'.join(lines) + '\n', capture_output=True, text=True)
    out = [l.split() for l in p.stdout.split('\n') if l]
    done = [x[1] for x in out if x[0] == 'D']
    if p.returncode or done != [l.split()[0] for l in lines]:
        print('chunk %d incomplete (rc %d), will be retried on the next run' % (i, p.returncode), flush=True)
        return
    with open(path(i) + '.tmp', 'w') as f:
        f.write(''.join('%s\t%s\t%s\t%s\n' % tuple(x[1:5]) for x in out if x[0] == 'P'))
        f.write('#done\t%d\t%.1f\n' % (len(lines), time.time() - t))
        f.flush(); os.fsync(f.fileno())
    os.rename(path(i) + '.tmp', path(i))


def status(chunks, quiet=False):
    n = p = 0; secs = 0.0; k = 0
    for i in range(len(chunks)):
        if os.path.exists(path(i)):
            L = open(path(i)).read().split('\n')[:-1]
            d = L[-1].split('\t'); n += int(d[1]); secs += float(d[2]); p += len(L) - 1; k += 1
    total = sum(map(len, chunks))
    print('chunks %d/%d, machines %d/%d, proved %d (%.2f%%), %.1f core-h, est. remaining core-h %.1f'
          % (k, len(chunks), n, total, p, 100 * p / max(n, 1), secs / 3600, secs / max(n, 1) * (total - n) / 3600))
    return k == len(chunks)


def main():
    chunks = setup(); cmd = sys.argv[1]
    if cmd == 'run':
        w = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else os.cpu_count()
        todo = [i for i in range(len(chunks)) if not os.path.exists(path(i))]
        if '--limit' in sys.argv:
            todo = todo[:int(sys.argv[sys.argv.index('--limit') + 1])]
        with ThreadPoolExecutor(w) as ex:
            list(ex.map(lambda i: chunk(i, chunks[i]), todo))
        status(chunks)
    elif cmd == 'status':
        status(chunks)
    elif cmd == 'collect':
        if not status(chunks):
            sys.exit('sweep not finished')
        M = dict(l.split() for c in chunks for l in c)
        rows = [l.split('\t') for i in range(len(chunks)) for l in open(path(i)).read().split('\n') if l and l[0] != '#']
        rows.sort(key=lambda x: int(x[0]))
        with open(R + '/proofs.tsv', 'w') as f:
            f.write(''.join('%s\t%s\t%s\t%s\t%s\n' % (x[0], M[x[0]], x[1], x[2], x[3]) for x in rows))
        print('wrote', len(rows), 'proofs')


if __name__ == '__main__':
    main()
