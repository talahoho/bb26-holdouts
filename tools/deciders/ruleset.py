"""Rule-set decider ("nested bouncer"): finds a ruleset certificate (see ruleset_check.py) for machines whose sweep S(n) -> S(n+1)
contains inner loops.  A failure proves nothing; a certificate is only believed after ruleset_check.check accepts it.

Search.  The family S(n) comes from bouncer.py (left-edge events of the real run).  The derivation S(n) ->* S(n+1) is simulated
symbolically (ruleset_check._step: exact steps, chain rule for blocks, peeling).  While simulating, the configurations since the last lemma
application are kept; when the current configuration has the same SHAPE as an earlier one (same state and head cell, same sequence of
literal cells / literal runs / blocks) and every block exponent and run length differs by a constant, the segment between them is a
LOOP TRIP.  Then
  1. the trip rule R: items that change get fresh parameters (drains: constant change < 0, growers: > 0), lhs = earlier configuration,
     rhs = the later one; lower bounds are tried from the instance downwards; R is proved by the same derivation (recursively, so inner
     loops of the trip become lemmas first: this is the nesting);
  2. the iterated rule T(s) = "s+1 trips", proved by induction on s with the mechanical proof [R] and [R, T(s-1)];
  3. T is applied from the earlier configuration with the largest trip count that keeps every drain above its lower bound
     (the count is an affine form in the outer parameters; its integrality is checked by divisibility), and the derivation goes on.
The certificate is checked by ruleset_check (independent code).
usage: python3 tools/deciders/ruleset.py <machine string | id> [--budget STEPS] [--cert FILE]
"""
import os, sys, time, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import tm
import bouncer
import ruleset_check as rc
from ruleset_check import lin, l_add, l_sub, l_scale, l_subst, l_nonneg, l_is_const, Fail
VERSION = 'ruleset-1'


def l_str(a):
    c, t = a
    parts = []
    for n, k in t:
        parts.append(('%s' % n) if k == 1 else '%d*%s' % (k, n))
    s = '+'.join(parts)
    if c or not s:
        s = (s + ('+%d' % c if c > 0 else '%d' % c)) if s else str(c)
    return s.replace('+-', '-')


def half_json(H):
    return [x if isinstance(x, int) else {'w': list(x[0]), 'e': l_str(x[1])} for x in H]


def cfg_json(c):
    return {'q': c[0], 'h': c[1], 'L': half_json(c[2]), 'R': half_json(c[3])}


# ---------- shapes ----------
def runs(H):
    """Group a normalised half tape into ('c', v) cells, ('r', v, k) literal runs (k >= 2), ('b', w, e) blocks."""
    out = []; i = 0
    while i < len(H):
        x = H[i]
        if isinstance(x, int):
            j = i
            while j + 1 < len(H) and H[j + 1] == x:
                j += 1
            k = j - i + 1
            out.append(('c', x) if k == 1 else ('r', x, k))
            i = j + 1
        else:
            out.append(('b', x[0], x[1])); i += 1
    return out


def shape(cfg):
    return (cfg[0], cfg[1], tuple((x[0], x[1]) for x in runs(cfg[2])), tuple((x[0], x[1]) for x in runs(cfg[3])))


class Search:
    def __init__(self, T, max_steps=4000, max_depth=4, deadline=None):
        self.T = T; self.max_steps = max_steps; self.max_depth = max_depth
        self.rules = []; self.cnt = 0; self.failed = set(); self.deadline = deadline
        self.known = {}

    def name(self, p):
        self.cnt += 1
        return '%s%d' % (p, self.cnt)

    # ---- derivation with loop discovery ----
    def derive(self, start, target, lo, depth):
        cfg = rc._norm_cfg(start, lo); target = rc._norm_cfg(target, lo)
        hints = []; hist = []
        for _ in range(self.max_steps):
            if cfg == target:
                return hints
            if self.deadline and time.time() > self.deadline:
                raise Fail('time limit')
            hist.append(cfg)
            if depth < self.max_depth:
                r = self.loop(hist, lo, depth)
                if r is not None:
                    hint, cfg = r
                    hints.append(hint); hist = []
                    continue
            cfg = rc._step(self.T, cfg, lo)
        raise Fail('target not reached')

    def loop(self, hist, lo, depth):
        cur = hist[-1]; sh = shape(cur)
        for i in range(len(hist) - 2, -1, -1):
            if shape(hist[i]) != sh:
                continue
            key = (sh, tuple(sorted(lo.items())), str(hist[i]), str(cur))
            if key in self.failed:
                return None
            r = self.try_loop(hist[i], cur, lo, depth)
            if r is None:
                self.failed.add(key)
                continue
            del hist[i:]
            return r
        return None

    def try_loop(self, c0, c1, lo, depth):
        """c0 and c1 have the same shape.  Return (hint, config after the iterated loop) or None."""
        items = []          # per side: list of item descriptions
        changes = []        # (side, index, delta, kind)
        for side in (2, 3):
            r0 = runs(c0[side]); r1 = runs(c1[side])
            lst = []
            for idx, (a, b) in enumerate(zip(r0, r1)):
                if a[0] == 'c':
                    lst.append(('c', a[1])); continue
                if a[0] == 'r':
                    d = b[2] - a[2]; cur = lin(a[2]); kind = 'r'
                else:
                    d = l_sub(b[2], a[2])
                    if not l_is_const(d):
                        return None
                    d = d[0]; cur = a[2]; kind = 'b'
                lst.append((kind, a[1], cur, d))
            items.append(lst)
        deltas = [x for lst in items for x in lst if x[0] != 'c' and x[3] != 0]
        if not deltas or not any(x[3] < 0 for x in deltas):
            return None
        if len(deltas) > 6:
            return None
        # parameter names and candidate lower bounds
        order = []
        for si, lst in enumerate(items):
            for idx, x in enumerate(lst):
                if x[0] != 'c' and x[3] != 0:
                    order.append((si, idx))
        names = {pos: 'p%d_%d' % (self.cnt, k) for k, pos in enumerate(order)}
        cands = []
        for pos in order:
            x = items[pos[0]][pos[1]]
            d = x[3]; e = x[2]
            if d < 0:
                cands.append(list(range(-d, -d + 3)))
            else:
                v = e[0] + sum(k * lo.get(n, 0) for n, k in e[1]) if all(k >= 0 for _, k in e[1]) else 0
                cands.append(list(range(max(v, 0), max(v - 3, -1), -1)))
        import itertools
        for los in itertools.islice(itertools.product(*cands), 40):
            snap = len(self.rules)
            try:
                r = self.build(c0, c1, items, order, names, dict(zip(order, los)), lo, depth)
                if r is not None:
                    return r
            except Fail:
                pass
            del self.rules[snap:]
        return None

    def build(self, c0, c1, items, order, names, los, lo, depth):
        # trip rule R
        params = dict(lo)
        for pos in order:
            params[names[pos]] = los[pos]

        def side_items(si):
            out = []
            for idx, x in enumerate(items[si]):
                if x[0] == 'c':
                    out.append(x[1])
                elif x[3] == 0:
                    out.extend([x[1]] * x[2][0]) if x[0] == 'r' else out.append((x[1], x[2]))
                else:
                    out.append(((x[1],) if x[0] == 'r' else x[1], lin(0, {names[(si, idx)]: 1})))
            return out

        def side_items_rhs(si):
            out = []
            for idx, x in enumerate(items[si]):
                if x[0] == 'c':
                    out.append(x[1])
                elif x[3] == 0:
                    out.extend([x[1]] * x[2][0]) if x[0] == 'r' else out.append((x[1], x[2]))
                else:
                    out.append(((x[1],) if x[0] == 'r' else x[1], lin(x[3], {names[(si, idx)]: 1})))
            return out
        # runs of unchanged length: 'r' kind with d == 0 keeps the cells (x[2] is a form holding the length)
        lhs = (c0[0], c0[1], side_items(0), side_items(1))
        rhs = (c0[0], c0[1], side_items_rhs(0), side_items_rhs(1))
        # the run item in side lists: a run is a block of the single cell value; a block keeps its word
        Rname = self.name('R')
        inner_start = len(self.rules)
        hintsR = self.derive(lhs, rhs, params, depth + 1)
        self.rules.append({'name': Rname, 'params': params, 'lhs': cfg_json(lhs), 'rhs': cfg_json(rhs), 'ind': None, 'proof': [h for h in hintsR]})
        # instance check: lhs(sigma) must be c0
        sig0 = {}
        for pos in order:
            x = items[pos[0]][pos[1]]
            sig0[names[pos]] = x[2]
        for n in lo:
            sig0[n] = lin(0, {n: 1})
        for k, f in sig0.items():
            if not l_nonneg(l_sub(f, lin(params[k])), lo):
                raise Fail('instance below lower bound')
        if rc._inst(lhs, sig0, lo) != rc._norm_cfg(c0, lo) or rc._inst(rhs, sig0, lo) != rc._norm_cfg(c1, lo):
            raise Fail('trip rule does not reproduce the observed segment')
        # iterated rule T(s): s+1 trips
        Tname = self.name('T')
        tparams = dict(lo); tparams['s'] = 0
        v = {}                    # item -> (param name in T, form of its value in T's lhs)
        sg = lin(0, {'s': 1})
        for pos in order:
            x = items[pos[0]][pos[1]]; d = x[3]; nm = 'u%s' % names[pos] if d < 0 else 'x%s' % names[pos]
            tparams[nm] = los[pos]
            v[pos] = (nm, l_add(lin(0, {nm: 1}), l_scale(sg, -d)) if d < 0 else lin(0, {nm: 1}))

        def t_side(si, post):
            out = []
            for idx, x in enumerate(items[si]):
                if x[0] == 'c':
                    out.append(x[1])
                elif x[3] == 0:
                    out.extend([x[1]] * x[2][0]) if x[0] == 'r' else out.append((x[1], x[2]))
                else:
                    f = v[(si, idx)][1]
                    if post:
                        f = l_add(f, l_scale(l_add(sg, lin(1)), x[3]))
                    out.append(((x[1],) if x[0] == 'r' else x[1], f))
            return out
        tl = (c0[0], c0[1], t_side(0, False), t_side(1, False))
        tr_ = (c0[0], c0[1], t_side(0, True), t_side(1, True))
        sigR_base = {names[pos]: l_str(lin(0, {v[pos][0]: 1})) for pos in order}
        sigR_step = {names[pos]: l_str(v[pos][1]) for pos in order}
        for n in lo:
            sigR_base[n] = n; sigR_step[n] = n
        sigT = {}
        for pos in order:
            x = items[pos[0]][pos[1]]
            nm = v[pos][0]
            sigT[nm] = nm if x[3] < 0 else l_str(lin(x[3], {nm: 1}))
        sigT['s'] = 's-1'
        for n in lo:
            sigT[n] = n
        self.rules.append({'name': Tname, 'params': tparams, 'lhs': cfg_json(tl), 'rhs': cfg_json(tr_), 'ind': 's',
                           'base': [{'rule': Rname, 'sigma': sigR_base}],
                           'step': [{'rule': Rname, 'sigma': sigR_step}, {'rule': Tname, 'sigma': sigT}]})
        # apply T from c0: choose the drain that runs out first
        sg_ = self.choose(items, order, los, lo)
        if sg_ is None:
            raise Fail('no trip count')
        sigma = {}
        sigma['s'] = sg_['s']
        for n in lo:
            sigma[n] = lin(0, {n: 1})
        for pos in order:
            x = items[pos[0]][pos[1]]; nm = v[pos][0]
            sigma[nm] = sg_['u'][pos] if x[3] < 0 else x[2]
        for k, f in sigma.items():
            if not l_nonneg(l_sub(f, lin(tparams[k])), lo):
                raise Fail('T instance below lower bound')
        cfg0 = rc._norm_cfg(c0, lo)
        if rc._inst(tl, sigma, lo) != cfg0:
            raise Fail('T lhs does not reproduce the configuration')
        out = rc._inst(tr_, sigma, lo)
        hint = {'rule': Tname, 'sigma': {k: l_str(f) for k, f in sigma.items()}}
        return hint, out

    def choose(self, items, order, los, lo):
        drains = [pos for pos in order if items[pos[0]][pos[1]][3] < 0]
        for d in drains:
            x = items[d[0]][d[1]]; dd = -x[3]
            f = l_sub(x[2], lin(los[d]))
            if any(k % dd for _, k in f[1]):
                continue
            r = f[0] % dd
            s = lin((f[0] - r) // dd, {n: k // dd for n, k in f[1]})
            if not l_nonneg(s, lo):
                continue
            u = {}
            ok = True
            for e in drains:
                y = items[e[0]][e[1]]
                ue = l_sub(y[2], l_scale(s, -y[3]))
                if not l_nonneg(l_sub(ue, lin(los[e])), lo):
                    ok = False; break
                u[e] = ue
            if ok:
                return {'s': s, 'u': u}
        return None


def _mk_item(x):
    if isinstance(x, int):
        return x
    return {'w': x['w'], 'e': ('%d*n+%d' % (x['a'], x['b'])) if x['a'] else str(x['b'])}


def family(cert):
    """bouncer certificate -> (params lo, lhs json, rhs json)."""
    L = [_mk_item(x) for x in cert['L']]; R = [_mk_item(x) for x in cert['R']]
    sh = lambda H: [x if isinstance(x, int) else {'w': x['w'], 'e': ('%d*n+%d' % (x['a'], x['b'] + x['a'])) if x['a'] else str(x['b'])} for x in H]
    lhs = {'q': cert['q'], 'h': cert['h'], 'L': L, 'R': R}
    rhs = {'q': cert['q'], 'h': cert['h'], 'L': sh(cert['L']), 'R': sh(cert['R'])}
    return lhs, rhs


def decide(string, budget=300_000, secs=60.0, max_steps=4000):
    t0 = time.time(); deadline = t0 + secs
    out = {'result': 'NO_RULESET_FOUND', 'tried': 0, 'secs': 0.0}
    for mirror in (False, True):
        s = bouncer._mirror(string) if mirror else string
        evs, halted = bouncer.events(s, budget)
        if halted is not None:
            out['result'] = 'HALTS'; out['halted_at'] = halted; return out
        if len(evs) < 12:
            continue
        T = tm.parse(s)
        for j, samp, segs, a, ex in bouncer._candidates(evs):
            for n0 in (0, 2, 4, 8):
                if n0 >= len(segs) - 2:
                    continue
                bc = bouncer.build(samp, segs, a, ex, n0)
                lhs_j, rhs_j = family(bc)
                try:
                    start = rc._parse_cfg(lhs_j); target = rc._parse_cfg(rhs_j)
                except Fail:
                    continue
                out['tried'] += 1
                S = Search(T, max_steps=max_steps, deadline=deadline)
                lo = {'n': n0}
                try:
                    hints = S.derive(start, target, lo, 0)
                except Fail as e:
                    out['last_fail'] = str(e)
                    continue
                cert = {'kind': 'ruleset', 'mirror': mirror, 'rules': S.rules, 'T0': bc['T0'],
                        'top': {'params': {'n': n0}, 'lhs': lhs_j, 'rhs': rhs_j, 'shift': {'n': 'n+1'}, 'proof': hints}}
                ok, msg, st = rc.check(string, cert)
                out['check_msg'] = msg
                if ok:
                    out.update({'result': 'PROVED_NONHALT', 'cert': cert, 'stride': j, 'mirror': mirror})
                    out['secs'] = round(time.time() - t0, 3)
                    return out
                if time.time() > deadline:
                    break
            if time.time() > deadline:
                break
    out['secs'] = round(time.time() - t0, 3)
    return out


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('machine'); ap.add_argument('--budget', type=int, default=300_000); ap.add_argument('--cert'); ap.add_argument('--secs', type=float, default=60.0)
    a = ap.parse_args()
    s = a.machine
    if s.isdigit(): s = tm.from_list(int(s))
    r = decide(tm.validate(s), a.budget, a.secs)
    cert = r.pop('cert', None)
    print({k: v for k, v in r.items()})
    if cert:
        print('rules:', len(cert['rules']), 'top hints:', len(cert['top']['proof']))
        if a.cert: json.dump(cert, open(a.cert, 'w'))


if __name__ == '__main__':
    main()
