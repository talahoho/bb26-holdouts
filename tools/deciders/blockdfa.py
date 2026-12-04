"""Block-DFA closure with generated automata (mxdys' RWL_mod in its CTL form), for k-symbol machines with any number of states.  Certificate kind
'blockdfa', re-checked by blockdfa_check.py (shares no code with this file).  A failure proves nothing.

What it is.  mxdys (Coq-BB5 / busycoq, CTL.v: module RWL_mod, used by CTL_decide_nonhalt and, with one automaton, by FAR) proves non-halting with a
*generated* regular tape language instead of a SAT-found one:
  * the tape is cut into blocks of b cells (macro machine as in repwl3.py, macro state 2*q+e); a block is one symbol of the automaton;
  * a DFA reads a half tape from the far (blank) end towards the head; its state is a bounded run-length history: a list of runs (block, count capped at
    mnc, count mod `mod`) of which the len1 most recent and the len2 oldest are kept (limit_length in CTL.v), the same generator for both halves;
  * a configuration is abstracted to (macro state, head block, left DFA state x, right DFA state r); the set of such tuples is closed under the macro step;
    a move enumerates the unknown block that comes back under the head by inverse DFA transitions.
Closure (see blockdfa_check.py for the proof):
  right move, block w written: x' = deltaL(x, w), and for every (r'', b) with deltaR(r'', b) = r: tuple (qs', b, x', r'');
  left move: r' = deltaR(r, w), and for every (x'', c) with deltaL(x'', c) = x: tuple (qs', c, x'', r').
The automata are NOT completed: only the transitions that a covered real configuration can have used are tabulated (edges traversed by right moves for the
left automaton, by left moves for the right one, plus the blank loops).  Inverse transitions come from these tabulated edges only; that is sound because
the block under the head was pushed by exactly such an earlier move (argument in blockdfa_check.py).  max_states bounds the tabulated states.
Tried first and abandoned: (1) the one-automaton FAR form (right half read by the reversed NFA of the same DFA): over-approximated tuples have no right-hand
predecessor and the search ends in NO_PREIMAGE; (2) completing the DFA over the whole block table: the state space explodes (0 of 12 published rows).
Differences from mxdys: event queue written as index lists; deterministic budgets (states, tuples, block steps) plus wall time.
Parameters: b, mnc, mod, len1, len2, max_states, max_tuples, block_steps, secs.
usage: python3 tools/deciders/blockdfa.py <machine string | id> [--b B] [--mnc N] [--mod M] [--len1 A] [--len2 B] [--cert FILE]
"""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import repwl3
VERSION = 'blockdfa-1'


def limit_length(len1, len2, ls):
    if len1 == 0:
        return ls if len(ls) <= len2 else ls[1:]
    if not ls:
        return ()
    return (ls[0],) + limit_length(len1 - 1, len2, ls[1:])


def gen_trans(x, y, mnc, mod, len1, len2):
    """mxdys' RWL_mod dfa_trans on a state x (tuple of runs (block, capped count, count mod `mod`), most recent first) reading block y (0 = blank)."""
    if not x:
        return () if y == 0 else ((y, 1, 1),)
    x0, n, m = x[0]
    if x0 == y:
        nx = ((x0, n + 1 if n < mnc else mnc, (m + 1) % mod),) + x[1:]
    else:
        nx = ((y, 1, 1),) + x
    return limit_length(len1, len2, nx)


def decide(string, b=1, mnc=3, mod=2, len1=2, len2=2, max_states=20_000, max_tuples=200_000, block_steps=repwl3.STEP_CAP, secs=60.0):
    """dict(result, ...): PROVED_NONHALT | HALT_REACHABLE_IN_ABSTRACTION | LIMIT (reason in 'limit')."""
    t0 = time.time()
    nq, nk, Tm = repwl3.parse_machine(string)
    M = repwl3.Blocks(Tm, b, block_steps)
    states = [()]; sid = {(): 0}
    EL = {(0, 0): 0}; ER = {(0, 0): 0}                 # tabulated edges (state, block) -> state
    preL = {0: [(0, 0)]}; preR = {0: [(0, 0)]}          # target -> [(block, source)]
    rm = {}; lm = {}                                    # right-move tuples by r: [(qs2, x2)]; left-move tuples by x: [(qs2, r2)]
    A = {(0, 0, 0, 0)}; queue = [(0, 0, 0, 0)]

    def out(res, **kw):
        d = {'result': res, 'states': len(states), 'tuples': len(A), 'blocks': len(M.table), 'secs': round(time.time() - t0, 3), 'b': b, 'mnc': mnc, 'mod': mod, 'len1': len1, 'len2': len2}
        d.update(kw)
        if res == 'PROVED_NONHALT':
            d['cert'] = {'kind': 'blockdfa', 'b': b, 'blocks': [list(x) for x in M.table], 'states': len(states),
                         'edgesL': [[p, c, q] for (p, c), q in sorted(EL.items())], 'edgesR': [[p, c, q] for (p, c), q in sorted(ER.items())],
                         'tuples': [list(t) for t in sorted(A)], 'generator': {'name': 'rwl_mod', 'mnc': mnc, 'mod': mod, 'len1': len1, 'len2': len2}}
        return d

    def trans(p, c):
        y = gen_trans(states[p], c, mnc, mod, len1, len2)
        j = sid.get(y)
        if j is None:
            j = len(states); states.append(y); sid[y] = j
        return j

    def add(t):
        if t not in A:
            A.add(t); queue.append(t)

    ctr = 0
    while queue:
        t = queue.pop()
        qs, a, x, r = t
        res = M.step(qs, a)
        if res is None: return out('HALT_REACHABLE_IN_ABSTRACTION')
        if res == 'timeout': return out('LIMIT', limit='block_steps')
        if res == 'loop': continue
        w, d, qs2 = res
        if d == 1:
            if (x, w) not in EL:
                y = trans(x, w); EL[(x, w)] = y; preL.setdefault(y, []).append((w, x))
                for (q3, r3) in lm.get(y, ()): add((q3, w, x, r3))
            x2 = EL[(x, w)]
            rm.setdefault(r, []).append((qs2, x2))
            for (c, r2) in list(preR.get(r, ())): add((qs2, c, x2, r2))
        else:
            if (r, w) not in ER:
                y = trans(r, w); ER[(r, w)] = y; preR.setdefault(y, []).append((w, r))
                for (q3, x3) in rm.get(y, ()): add((q3, w, x3, r))
            r2 = ER[(r, w)]
            lm.setdefault(x, []).append((qs2, r2))
            for (c, x2) in list(preL.get(x, ())): add((qs2, c, x2, r2))
        if len(states) > max_states: return out('LIMIT', limit='max_states')
        if len(A) > max_tuples: return out('LIMIT', limit='max_tuples')
        ctr += 1
        if (ctr & 255) == 0 and time.time() - t0 > secs: return out('LIMIT', limit='secs')
    return out('PROVED_NONHALT')


def main():
    import argparse, json
    ap = argparse.ArgumentParser()
    ap.add_argument('machine'); ap.add_argument('--b', type=int, default=1); ap.add_argument('--mnc', type=int, default=3)
    ap.add_argument('--mod', type=int, default=2); ap.add_argument('--len1', type=int, default=2); ap.add_argument('--len2', type=int, default=2)
    ap.add_argument('--max-states', type=int, default=20_000); ap.add_argument('--cert')
    a = ap.parse_args()
    s = a.machine
    if s.isdigit():
        import tm
        s = tm.from_list(int(s))
    r = decide(s, a.b, a.mnc, a.mod, a.len1, a.len2, a.max_states)
    cert = r.pop('cert', None)
    print(r)
    if cert:
        import blockdfa_check
        ok, msg, _ = blockdfa_check.check(s, cert)
        print('independent check:', ok, msg)
        if a.cert: json.dump(cert, open(a.cert, 'w'))


if __name__ == '__main__':
    main()
