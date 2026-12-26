"""Re-derive every proof's certificate with `bdfa --cert` and accept it only if the independent Python checker (tools/deciders/blockdfa_tag_check.py) does.
Untagged, unmirrored certificates are additionally checked by the older blockdfa_check.py.
usage: python3 verify.py <ladder file> <proofs tsv: id, machine, rung, ...> <out tsv>     resumable: ids already in <out> are skipped"""
import sys, os, json, gzip, subprocess, tempfile, multiprocessing as mp
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '../../tools/deciders'))
import blockdfa_check, blockdfa_tag_check


def certificate(mid, m, rung):
    """The certificate of one ladder rung on one machine, or None."""
    with tempfile.NamedTemporaryFile('w', suffix='.rung') as f:
        f.write(rung + '\n'); f.flush()
        out = subprocess.run([H + '/bdfa', f.name, '--cert'], input='%s %s\n' % (mid, m), capture_output=True, text=True).stdout
    for l in out.split('\n'):
        if l.startswith('CERT '):
            c = json.loads(l.split(' ', 2)[2])
            x = rung.split(',')
            c.update(kind='blockdfa_tag', mirror=len(x) > 13 and x[13] == '1')
            return c


def one(p):
    mid, m, k, rung = p
    c = certificate(mid, m, rung)
    if c is None:
        return mid, m, k, 'FAIL', 'not reproduced'
    ok, msg, st = blockdfa_tag_check.check(m, c)
    if ok and c['tag'] == 0 and not c['mirror']:
        ok, msg2, _ = blockdfa_check.check(m, dict(c, kind='blockdfa'))
        msg += '; blockdfa_check: ' + ('OK' if ok else msg2)
    return mid, m, k, 'OK' if ok else 'FAIL', msg


if __name__ == '__main__':
    ladder = [l for l in open(sys.argv[1]).read().split('\n') if l and l[0] != '#']
    done = {l.split('\t')[0] for l in open(sys.argv[3])} if os.path.exists(sys.argv[3]) else set()
    todo = [(p[0], p[1], p[2], ladder[int(p[2])]) for p in (l.rstrip('\n').split('\t') for l in (gzip.open(sys.argv[2], 'rt') if sys.argv[2].endswith('.gz') else open(sys.argv[2])) if l.strip()) if p[0] not in done]
    bad = 0
    with open(sys.argv[3], 'a') as o, mp.Pool(os.cpu_count()) as pool:
        for n, r in enumerate(pool.imap_unordered(one, todo, chunksize=8), 1):
            o.write('\t'.join(r) + '\n'); bad += r[3] != 'OK'
            if n % 500 == 0:
                o.flush()
    print('checked', len(todo), 'failed', bad, 'previously done', len(done))
