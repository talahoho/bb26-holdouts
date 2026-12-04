#!/usr/bin/env python3
"""Run the rule-set decider over every list machine that has no Proved/Halts record; write a TSV with a failure taxonomy.
usage: python3 tools/ruleset_sweep.py OUT.tsv [--secs 20] [--jobs 2] [--certs DIR]
Columns: id, result, candidates tried, class, seconds, detail.  Classes: no_family (bouncer found no left-edge family: the machine is not
a bouncer-shaped sweep, so the rule-set search has nothing to start from), time_limit (symbolic derivation did not reach S(n+1) in time:
typical of exponential / Hanoi-style sweeps that need recursive lemmas), derivation_failed (other), proved (certificate accepted by
ruleset_check; written to --certs), halts.  A non-proved row proves nothing."""
import sys, os, json, glob, time, argparse
from multiprocessing import Pool
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'tools', 'deciders'))
import tm, ruleset


def work(a):
    i, secs, certs = a
    t = time.time()
    try:
        r = ruleset.decide(tm.validate(tm.from_list(i)), 300000, secs)
    except Exception as e:
        r = {'result': 'ERR', 'last_fail': repr(e), 'tried': 0}
    cert = r.pop('cert', None)
    if r['result'] == 'PROVED_NONHALT':
        cls = 'proved'
        if certs:
            json.dump(cert, open(os.path.join(certs, 'c%d.json' % i), 'w'))
    elif r['result'] == 'HALTS':
        cls = 'halts'
    elif not r.get('tried'):
        cls = 'no_family'
    elif 'time limit' in r.get('last_fail', ''):
        cls = 'time_limit'
    else:
        cls = 'derivation_failed'
    return '%d\t%s\t%s\t%s\t%.1f\t%s' % (i, r['result'], r.get('tried', 0), cls, time.time() - t, r.get('last_fail', r.get('check_msg', '')))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--secs', type=float, default=20.0)
    ap.add_argument('--jobs', type=int, default=2); ap.add_argument('--certs')
    a = ap.parse_args()
    done = set()
    for f in glob.glob(os.path.join(ROOT, 'machines', '*', 'result.json')):
        if json.load(open(f))['status'] in ('Proved', 'Halts'):
            done.add(int(f.split(os.sep)[-2]))
    ids = [i for i in range(500000, 500501) if i not in done]
    if a.certs: os.makedirs(a.certs, exist_ok=True)
    with Pool(a.jobs) as p, open(a.out, 'w') as o:
        o.write('id\tresult\ttried\tclass\tsecs\tdetail\n')
        for row in p.imap_unordered(work, [(i, a.secs, a.certs) for i in ids]):
            o.write(row + '\n'); o.flush()


if __name__ == '__main__':
    main()
