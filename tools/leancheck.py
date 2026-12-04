#!/usr/bin/env python3
"""Check that the `delta` table of a Lean proof file is exactly the machine string.

usage: leancheck.py <file.lean> <machine id | string>     (library: leancheck.check(path, string) -> (ok, msg))
Parses lines of the form `| .A, 3 => some (w, .R, .B)` / `| .B, 2 => none` between `def delta` and the next
blank line; any (state, symbol) cell not listed (including the `_ , _` fallback) is a halt.  A hand-typed machine
with one wrong transition once cost a withdrawn proof; this makes that mistake detectable mechanically.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tm
CELL = re.compile(r'\|\s*\.([AB])\s*,\s*(\d)\s*=>\s*(none|some\s*\(\s*(\d)\s*,\s*\.([LR])\s*,\s*\.([AB])\s*\))')


def check(path, string):
    src = open(path).read()
    m = re.search(r'def delta\b.*?\n\s*\n', src, re.S)
    if not m:
        return False, 'no `def delta` block found'
    got = {}
    for c in CELL.finditer(m.group(0)):
        st, v = 'AB'.index(c.group(1)), int(c.group(2))
        if (st, v) in got:
            return False, 'duplicate delta cell %s%d' % (c.group(1), v)
        got[(st, v)] = None if c.group(3) == 'none' else (int(c.group(4)), 1 if c.group(5) == 'R' else -1, 'AB'.index(c.group(6)))
    T = tm.parse(string)
    bad = [('AB'[k[0]] + str(k[1]), got.get(k), T[k]) for k in T if got.get(k) != T[k]]
    if bad:
        return False, 'delta differs from the machine string at %s' % bad[:3]
    if 'sorry' in re.sub(r'/-.*?-/|--[^\n]*', '', src, flags=re.S):
        return False, 'contains sorry'
    return True, 'delta equals the machine string (%d cells), no sorry' % len(T)


if __name__ == '__main__':
    a = sys.argv[1:]
    s = tm.from_list(int(a[1])) if a[1].isdigit() else a[1]
    ok, msg = check(a[0], s)
    print(('OK ' if ok else 'FAIL ') + msg)
    sys.exit(0 if ok else 1)
