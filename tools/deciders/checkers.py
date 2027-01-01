"""Dispatch a certificate to its independent checker by `kind`.  Every checker is a separate module that shares no code
with the corresponding search (see each module's docstring for the soundness argument).

    check(string, cert) -> (ok, message, stats, checker_version)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import certcheck, block_cps_check, repwl_check, far_check, bouncer_check, wfar_check, repwl3_check, blockdfa_check, blockdfa_mem_check, repwlmod_check, backward_check, ctl_check, bcps_h_check, ruleset_check, blockdfa_tag_check, blockdfa_reg_check, blockdfa_pds_check, ind_check

CHECKERS = {'blockdfa_mem': blockdfa_mem_check, 'ngram_cps': certcheck, 'block_cps': block_cps_check, 'repwl': repwl_check, 'far': far_check, 'bouncer': bouncer_check, 'wfar': wfar_check, 'repwl3': repwl3_check, 'blockdfa': blockdfa_check, 'repwlmod': repwlmod_check, 'backward': backward_check, 'ctl': ctl_check, 'bcps_h': bcps_h_check, 'ruleset': ruleset_check, 'blockdfa_tag': blockdfa_tag_check, 'blockdfa_reg': blockdfa_reg_check, 'blockdfa_pds': blockdfa_pds_check, 'ind': ind_check}
VERSION = '+'.join(m.VERSION for m in CHECKERS.values())


def check(string, cert):
    mod = CHECKERS.get(cert.get('kind')) if isinstance(cert, dict) else None
    if mod is None:
        return False, 'unknown certificate kind %r' % (cert.get('kind') if isinstance(cert, dict) else cert,), {}, None
    ok, msg, st = mod.check(string, cert)
    return ok, msg, st, mod.VERSION


CHECKER_FILE = {'ngram_cps': 'tools/deciders/certcheck.py', 'block_cps': 'tools/deciders/block_cps_check.py',
                'repwl': 'tools/deciders/repwl_check.py', 'far': 'tools/deciders/far_check.py', 'bouncer': 'tools/deciders/bouncer_check.py', 'wfar': 'tools/deciders/wfar_check.py', 'repwl3': 'tools/deciders/repwl3_check.py', 'blockdfa': 'tools/deciders/blockdfa_check.py', 'repwlmod': 'tools/deciders/repwlmod_check.py', 'backward': 'tools/deciders/backward_check.py', 'ctl': 'tools/deciders/ctl_check.py', 'bcps_h': 'tools/deciders/bcps_h_check.py', 'ruleset': 'tools/deciders/ruleset_check.py', 'blockdfa_tag': 'tools/deciders/blockdfa_tag_check.py', 'blockdfa_reg': 'tools/deciders/blockdfa_reg_check.py', 'blockdfa_pds': 'tools/deciders/blockdfa_pds_check.py', 'ind': 'tools/deciders/ind_check.py'}


def describe(cert):
    """One-line description of a certificate for notes (what kind, which parameters)."""
    k = cert['kind']
    if k == 'ind':
        return 'inductive accelerator: loop rules and round map (%s)' % cert['text'].split('\n')[2]
    if k == 'ngram_cps':
        return 'n-gram closed position set (n=%s, history=%s%s)' % (cert['n'], cert['hist'], ' LRU' if cert['lru'] else '')
    if k == 'block_cps':
        return 'block n-gram closed position set (block size b=%s, n=%s)' % (cert['b'], cert['n'])
    if k == 'repwl':
        return 'repeated word list (block size b=%s, longest word %s, fold after %s copies, %d configs)' % (cert['b'], cert['Lmax'], cert['m'], len(cert['configs']))
    if k == 'far':
        return 'finite automata reduction (%d states, %s, %s)' % (cert['d'], 'one automaton for the whole tape' if cert.get('shared') else 'separate left/right automata', 'deterministic' if cert.get('det') else 'nondeterministic')
    if k == 'bouncer':
        nb = sum(1 for x in cert['L'] + cert['R'] if not isinstance(x, int))
        return 'bouncer induction (%d periodic regions growing linearly per sweep, base case at step %s%s)' % (nb, cert['T0'], ', mirrored' if cert.get('mirror') else '')
    if k == 'repwl3':
        return 'repeated word list, literature form (block size b=%s, exponent threshold T=%s, %d configs, %d blocks)' % (cert['b'], cert['T'], len(cert['configs']), len(cert['blocks']))
    if k == 'repwlmod':
        return 'repeated word list with modular exponents (block size b=%s, threshold T=%s, modulus m=%s, %d configs, %d blocks)' % (cert['b'], cert['T'], cert['m'], len(cert['configs']), len(cert['blocks']))
    if k == 'blockdfa':
        g = cert.get('generator', {})
        return 'block-DFA closure, mxdys RWL_mod form (block size b=%s, count cap %s, modulus %s, history %s+%s runs; %d automaton states, %d tuples, %d blocks)' % (cert['b'], g.get('mnc'), g.get('mod'), g.get('len1'), g.get('len2'), cert['states'], len(cert['tuples']), len(cert['blocks']))
    if k == 'blockdfa_tag':
        return 'tagged block-DFA closure (block size b=%s, tag mode %s%s; %d automaton states, %d tuples, %d symbols)' % (cert['b'], cert['tag'], ', mirrored' if cert.get('mirror') else '', cert['states'], len(cert['tuples']), len(cert['blocks']))
    if k == 'blockdfa_mem':
        return 'block-DFA closure with head memory stored in the tags (block size b=%s; %d automaton states, %d tuples, %d symbols; setting: %s)' % (cert['b'], cert['states'], len(cert['tuples']), len(cert['blocks']), cert['rung'])
    if k == 'blockdfa_reg':
        return 'tagged block-DFA closure with head register (block size b=%s; %d automaton states, %d tuples, %d symbols; setting: %s)' % (cert['b'], cert['states'], len(cert['tuples']), len(cert['blocks']), cert['rung'])
    if k == 'blockdfa_pds':
        return 'one-sided pushdown closure: tagged block DFA on the left, saturated NFA on the right (block size b=%s; %d DFA states, %d NFA transitions, %d symbols; setting: %s)' % (cert['b'], cert['states'], len(cert['nfa']), len(cert['blocks']), cert['rung'])
    if k == 'backward':
        return 'backward reasoning from the halting cells (radius k=%s, %d patterns closed under predecessors, start configuration not matched)' % (cert['k'], len(cert['patterns']))
    if k == 'bcps_h':
        return 'block n-gram closed position set with history (block size b=%s, n=%s, history %s%s, %d symbols)' % (cert['b'], cert['n'], cert['hist'], ' LRU' if cert['lru'] else '', len(cert['symbols']))
    if k == 'ctl':
        return 'closed tape language, block sets per side (block size b=%s, offset %s, start after %s block exits, %d macro states)' % (cert['b'], cert['offset'], cert['cutoff'], len(cert['table']))
    if k == 'ruleset':
        nind = sum(1 for r in cert['rules'] if r.get('ind'))
        nh = sum(len(r.get('proof', [])) + len(r.get('base', [])) + len(r.get('step', [])) for r in cert['rules']) + len(cert['top'].get('proof', []))
        return 'rule-set induction (%d lemmas, %d proved by induction, %d lemma applications, base case at step %s%s)' % (len(cert['rules']), nind, nh, cert['T0'], ', mirrored' if cert.get('mirror') else '')
    if k == 'wfar':
        nw = sum(1 for key in ('L', 'R') for row in cert[key]['delta'] for (_, w) in row if w)
        return 'MITM weighted finite automata reduction (%d / %d WA states, %d non-zero weights, %d accepted tuples%s)' % (
            len(cert['L']['delta']), len(cert['R']['delta']), nw, len(cert['accept']), '' if nw else '; weights all zero: a plain MITM-DFA, regular language')
    return k
