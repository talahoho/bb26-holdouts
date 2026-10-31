#!/usr/bin/env python3
"""Stage 0: intake and verification.

usage: intake.py <id> [--string S]
Writes machines/<id>/m.txt (if absent; if present it must equal the list line) and
machines/<id>/auto/stage0.json.  The string is always taken from the list by script;
--string is only for machines outside the slice (it is then checked for well-formedness only).
"""
import sys, os, json, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tm

VERSION = 'stage0-1'


def static_structure(s):
    T = tm.parse(s)
    halts = [('AB'[st], v) for (st, v), r in sorted(T.items()) if r is None]
    # over-approximation of reachable (state, read) cells: a state is entered when some transition goes to it,
    # a symbol can be read if it is blank or is written by some transition.
    written = {0}
    entered = {0}
    changed = True
    while changed:
        changed = False
        for (st, v), r in T.items():
            if r is None or st not in entered or v not in written:
                continue
            w, d, ns = r
            if w not in written: written.add(w); changed = True
            if ns not in entered: entered.add(ns); changed = True
    reach = [('AB'[st], v) for (st, v) in sorted(T) if st in entered and v in written]
    halts_reach = [h for h in halts if (h[0], h[1]) in set(reach)]
    # sweep rules: transitions that keep the state and the direction (self loops move the head along a run)
    selfloops = []
    pairs = []
    for (st, v), r in sorted(T.items()):
        if r is None: continue
        w, d, ns = r
        if ns == st:
            selfloops.append({'cell': '%s%d' % ('AB'[st], v), 'write': w, 'dir': 'R' if d > 0 else 'L'})
    dirs = {'AB'[st]: {'R': sum(1 for v in range(6) if T[(st, v)] and T[(st, v)][1] > 0),
                       'L': sum(1 for v in range(6) if T[(st, v)] and T[(st, v)][1] < 0)} for st in (0, 1)}
    # symbols never written: they can only come from the blank tape (here: none besides 0) - report unused ones
    writes = sorted({r[0] for r in T.values() if r})
    never_written = [v for v in range(1, 6) if v not in writes]
    return {
        'halting_cells': ['%s%d' % h for h in halts],
        'halting_cells_in_overapprox': ['%s%d' % h for h in halts_reach],
        'self_loop_transitions': selfloops,
        'moves_per_state': dirs,
        'symbols_never_written': never_written,
    }


_listkeys_cache = os.path.join(tm.ROOT, '.cache', 'list_keys.json')


def list_keys(steps=5000):
    """Canonical keys of every list machine (cached; the cache is keyed by the list contents)."""
    L = tm.read_list()
    tag = tm.sha('\n'.join(L) + str(steps) + VERSION)
    if os.path.exists(_listkeys_cache):
        try:
            d = json.load(open(_listkeys_cache))
            if d.get('tag') == tag:
                return d['keys']
        except Exception:
            pass
    keys = []
    for s in L:
        k, st = tm.used_cells_key(s, steps)
        keys.append([k, st])
    os.makedirs(os.path.dirname(_listkeys_cache), exist_ok=True)
    json.dump({'tag': tag, 'keys': keys}, open(_listkeys_cache, 'w'))
    return keys


def run(mid, string=None, write=True):
    mid = int(mid)
    mdir = os.path.join(tm.ROOT, 'machines', str(mid))
    L = tm.read_list()
    in_slice = 1 <= tm.id_to_line(mid) <= len(L)
    if in_slice:
        s = L[tm.id_to_line(mid) - 1]
        if string is not None and tm.validate(string) != s:
            raise SystemExit('--string differs from the list line for %d' % mid)
        source = 'list line %d' % tm.id_to_line(mid)
    else:
        if string is None:
            raise SystemExit('id %d is outside the slice; pass --string' % mid)
        s = tm.validate(string)
        source = 'argument (outside the slice list, not checked against a list)'
    mfile = os.path.join(mdir, 'm.txt')
    if os.path.exists(mfile):
        old = open(mfile).read().strip()
        if old != s:
            raise SystemExit('machines/%d/m.txt differs from the %s' % (mid, source))
    elif write:
        os.makedirs(mdir, exist_ok=True)
        open(mfile, 'w').write(s + '\n')
    key, stable = tm.used_cells_key(s)
    # duplicates / equivalents inside the slice list and among the machine folders
    same = []
    keys = list_keys()
    for i, (k, st) in enumerate(keys):
        if k == key and (not in_slice or i != tm.id_to_line(mid) - 1):
            same.append({'id': tm.LIST_BASE_ID + i, 'string': L[i]})
    out = {
        'version': VERSION,
        'id': mid,
        'string': s,
        'source': source,
        'in_slice': in_slice,
        'm_txt_matches': True,
        'canonical_key': key,
        'canonical_key_stable': stable,
        'equivalent_in_list': same,
        'static': static_structure(s),
    }
    if write:
        adir = os.path.join(mdir, 'auto')
        os.makedirs(adir, exist_ok=True)
        json.dump(out, open(os.path.join(adir, 'stage0.json'), 'w'), indent=1, sort_keys=True)
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('id', type=int)
    ap.add_argument('--string')
    a = ap.parse_args()
    o = run(a.id, a.string)
    print(json.dumps({k: o[k] for k in ('id', 'string', 'source', 'canonical_key_stable', 'equivalent_in_list')}, indent=1))
    print(json.dumps(o['static'], indent=1))
