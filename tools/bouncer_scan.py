"""Bouncer layer scan (stage 2k).  Classifies list machines by two independent facts measured on the real run; proves nothing.

  edge shape : at left-edge events (head reaches a new leftmost cell) the tape is cut into literal cells and periodic blocks;
               'affine' = same shape and exponents of polynomial degree 1 over the last 14 events at some stride (mirror tried).
  time law   : mean ratio t(e+1)/t(e) of the last 40 left-edge event times (budget 1.5e6 steps): <1.05 poly-like,
               1.05-1.2 slow growth, >=1.2 exponential-like; fewer than 20 events -> few-events.
A true bouncer has poly-like time AND affine edge shape.  Affine shape with exponential time is a counter that is only
tidy at the edge (500042).  usage: python3 tools/bouncer_scan.py [id ...]   (default: the whole list, TSV on stdout)
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'deciders'))
import tm, bouncer


def degree(seq, maxd=4):
    s = list(seq)
    for d in range(maxd + 1):
        if len(s) >= 3 and len(set(s)) == 1:
            return d
        s = [s[i + 1] - s[i] for i in range(len(s) - 1)]
        if len(s) < 3:
            return None
    return None


def edge_shape(evs):
    best = None
    for j in (1, 2, 3, 4, 6, 8, 12, 24):
        tail = evs[::-1][::j][::-1][-14:]
        if len(tail) < 14:
            continue
        its = [bouncer.segment(list(e[3])) for e in tail]
        sh = bouncer._shape(its[0])
        if any(bouncer._shape(x) != sh for x in its):
            continue
        ex = [[y[1] for y in x if not isinstance(y, int)] for x in its]
        if not ex[0]:
            continue
        degs = [degree([e[k] for e in ex]) for k in range(len(ex[0]))]
        c = 'nonpoly' if any(d is None for d in degs) else 'affine' if max(degs) == 1 else 'deg%d' % max(degs)
        if best is None or c == 'affine':
            best = c
    return best or 'none'


def scan(i, budget=1_500_000):
    s0 = tm.from_list(i)
    shape = 'none'; tl = None
    for mirror in (False, True):
        s = bouncer._mirror(s0) if mirror else s0
        evs, h = bouncer.events(s, budget)
        if h is not None:
            return (i, 'halts', h, 0.0)
        if len(evs) < 12:
            continue
        sh = edge_shape(evs)
        if sh == 'affine' or shape == 'none':
            shape = sh
        ts = [e[0] for e in evs]
        if len(ts) >= 20:
            tail = ts[-40:]
            r = sum(tail[k + 1] / tail[k] for k in range(len(tail) - 1)) / (len(tail) - 1)
            if tl is None or len(ts) > tl[0]:
                tl = (len(ts), r)
    if tl is None:
        return (i, shape, 'few-events', 0.0)
    return (i, shape, 'poly-like' if tl[1] < 1.05 else 'slow' if tl[1] < 1.2 else 'exponential-like', round(tl[1], 4))


if __name__ == '__main__':
    ids = [int(a) for a in sys.argv[1:]] or range(500000, 500501)
    print('id\tedge_shape\ttime_law\tratio')
    for i in ids:
        print('\t'.join(str(x) for x in scan(i)), flush=True)
