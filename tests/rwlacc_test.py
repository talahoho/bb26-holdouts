"""Tests for the RWLAcc port (tools/deciders/rwlacc.py).  Fast (about 10 s).
* busycoq's own examples (RWLAcc_v2.v, block sizes 2 and 3) are claimed non-halting, as in busycoq, and the induction step replays on the real machine.
* every macro step on the real trace of two machines is reproduced by the real simulator (soundness of the port's macro step).
* a corrupted loop (wrong block size in the instantiation) is rejected by the real-machine replay (negative control).
* halters are never claimed."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools')); sys.path.insert(0, os.path.join(HERE, '..', 'tools', 'deciders'))
import tm, rwlacc
import controls


def gparse(s):
    rows = s.split('_'); tbl = {}
    for q, row in enumerate(rows):
        for v in range(len(row) // 3):
            c = row[3 * v:3 * v + 3]
            tbl[(q, v)] = None if c == '---' else (int(c[0]), 1 if c[1] == 'R' else -1, 'ABCDEF'.index(c[2]))
    return rwlacc.Machine(tbl, len(rows[0]) // 3)


BUSYCOQ = [("1RB0LD_1RC0LE_1LA1LC_---1LA_1RF0LE_1RF1RB", 2), ("1RB0LE_0RC0RA_0RD0RC_1LE0RF_1LA0LD_0RE---", 2),
           ("1RB0LE_1RC1LE_1RD---_1RE0RF_1LA0LF_0LB0RC", 2), ("1RB0RD_1LC0LD_0LD0LB_0LE0RF_1RF1LB_1RA---", 2),
           ("1RB---_0LC0RB_1RA1RD_1LE1RE_0RC0LF_1LB1LD", 3)]


def rwlacc_tests(check):
    for s, b in BUSYCOQ:
        r = rwlacc.decide_machine(gparse(s), b, 3200, 0, 400000, 20)
        ok = r['result'] == 'CLAIMED_NONHALT' and all(isinstance(t, int) for _, t in r['loop_validation'])
        check('rwlacc: busycoq example %s (bsz %d) claimed, induction step replays on the real machine' % (s[:14], b), ok, str(r.get('result')))
    for mid, b in (('TRACE_A', 2), ('TRACE_B', 3)):
        M = gparse(getattr(controls, mid)); tr = []
        rwlacc.run_rwlacc(M, b, 3200, 0, 300, None, True, tr)
        n, bad = rwlacc.validate_trace(M, b, tr, 200000, 300)
        check('rwlacc: %d macro steps of %s (bsz %d) match the real machine' % (n, mid, b), n > 50 and not bad, str(bad[:1]))
    M = gparse(BUSYCOQ[0][0]); v, info = rwlacc.run_rwlacc(M, 2, 3200, 0, 400000, 20)
    bad_info = dict(info); c3 = info['c3']
    l, r_, s_, g = c3                                   # corrupt: change the state of the generalised configuration
    bad_info['c3'] = (l, r_, (s_ + 1) % 6, g)
    lv = rwlacc.validate_loop(M, 2, bad_info, imax=1, maxsteps=20000)
    check('rwlacc: replay rejects a loop with a corrupted state (negative control)', any(t is None or t == 'HALT' for _, t in lv), str(lv))
    for mid in ('HALTS_3E9', 'HALTS_4E8'):
        r = rwlacc.decide(getattr(controls, mid), bsz=2, secs=2)
        check('rwlacc: halter %s is not claimed' % mid, r['result'] != 'CLAIMED_NONHALT', r['result'])
