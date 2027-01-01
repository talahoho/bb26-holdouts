#!/usr/bin/env python3
"""Keep data/halters_multi_undefined.tsv, the one central list, complete: halters whose machine has two or more undefined transitions ('---').

A halter with k >= 2 undefined cells halts at exactly one of them; which one is not visible in the machine string.
This tool lists such halters that are missing from the table, and fills them in.

usage:
  multi_undefined_halters.py check                    exit 1 and list halters of data/halters.txt with >= 2 '---' not in the table,
                                                      and any table row that disagrees with halters.txt (run after every sweep)
  multi_undefined_halters.py add --sweep NAME [--detail TEXT] [--cell ID=A4 ...] [--secs 600]
                                                      determine the halting cell of every missing halter and append rows.
                                                      NAME = the sweep folder that found it (sweeps/NAME).
                                                      Halting cell: hl2 (tools/hl2.cpp prints haltq= halts=); halters of at most
                                                      2e10 steps are also run by plain simulation (tools/fast2.c) and the two must agree.
                                                      If hl2 does not finish, decide the cell otherwise (for example the
                                                      variant test below) and pass it with --cell ID=A4; the method is then 'manual'.

Variant test (engine independent, used for 299234): replace one '---' by a defined transition. If the variant still halts at exactly the
same step count, the halting cell is another one; if it does not halt there, the replaced cell was reached.

Cell naming: state letter then symbol, 'A4' = row A (first row), symbol 4.  Steps exclude the halting transition.
"""
import os, sys, re, subprocess, argparse, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HALTERS = os.path.join(ROOT, 'data', 'halters.txt')
CERTIFIED = os.path.join(ROOT, 'data', 'halters_certified.tsv')
TABLE = os.path.join(ROOT, 'data', 'halters_multi_undefined.tsv')
COLS = ['machine_id', 'machine_code', 'steps', 'n_undefined', 'undefined_cells', 'halt_cell', 'found_in_sweep', 'found_detail', 'halt_cell_method']


def undefined_cells(code):
    cells = []
    for r, row in enumerate(code.split('_')):
        for s in range(len(row) // 3):
            if row[3 * s:3 * s + 3] == '---':
                cells.append('%s%d' % (chr(65 + r), s))
    return cells


def read_halters():
    out = {}
    for l in open(HALTERS).read().splitlines()[1:]:
        if l.strip():
            i, c, st = l.split()[:3]
            out[i] = (c, st)
    if os.path.exists(CERTIFIED):       # no exact step count: 'certified', with the halting cell from the checker
        for l in open(CERTIFIED).read().splitlines()[1:]:
            q = l.split('\t')
            out[q[0]] = (q[1], 'certified')
    return out


def read_table():
    if not os.path.exists(TABLE):
        return {}
    rows = {}
    for l in open(TABLE).read().splitlines()[1:]:
        if l.strip():
            q = l.split('\t')
            rows[q[0]] = dict(zip(COLS, q))
    return rows


def problems():
    H, T = read_halters(), read_table()
    missing = [i for i, (c, _) in H.items() if len(undefined_cells(c)) >= 2 and i not in T]
    bad = []
    for i, r in T.items():
        if i not in H:
            bad.append('%s: not in halters.txt' % i); continue
        c, st = H[i]
        u = undefined_cells(c)
        if r['machine_code'] != c or r['steps'] != st: bad.append('%s: code or steps differ from halters.txt' % i)
        if len(u) < 2: bad.append('%s: fewer than two undefined cells' % i)
        if r['undefined_cells'] != ','.join(u) or r['n_undefined'] != str(len(u)): bad.append('%s: undefined cells wrong' % i)
        if r['halt_cell'] not in u: bad.append('%s: halt cell %s is not an undefined cell' % (i, r['halt_cell']))
    return missing, bad


def build_tool(src, out, cc):
    if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(src):
        subprocess.check_call([cc, '-O2', '-march=native', '-o', out, src])
    return out


def hl2_cell(code, secs, tmp):
    exe = build_tool(os.path.join(ROOT, 'tools', 'hl2.cpp'), os.path.join(tmp, 'hl2'), 'g++')
    out = subprocess.run([exe, code, str(secs), '26'], capture_output=True, text=True, timeout=secs + 300).stdout
    m = re.search(r'RES status=(\d+) steps=(\d+).* haltq=(\d+) halts=(\d+)', out)
    if not m or m.group(1) != '1': return None
    return int(m.group(2)), '%s%d' % (chr(65 + int(m.group(3))), int(m.group(4)))


def plain_cell(code, steps, tmp):
    exe = build_tool(os.path.join(ROOT, 'tools', 'fast2.c'), os.path.join(tmp, 'fast2'), 'gcc')
    mf = os.path.join(tmp, 'm.txt'); open(mf, 'w').write(code + '\n')
    out = subprocess.run([exe, mf, str(steps + 10)], capture_output=True, text=True).stdout
    m = re.search(r'HALT at step (\d+) state (\w) sym (\d+)', out)
    return (int(m.group(1)), '%s%s' % (m.group(2), m.group(3))) if m else None


def cmd_add(a):
    H, T = read_halters(), read_table()
    manual = dict(x.split('=') for x in a.cell)
    missing, _ = problems()
    tmp = tempfile.mkdtemp()
    new = []
    for i in missing:
        c, st = H[i]
        u = undefined_cells(c)
        if st == 'certified':
            cell = [l.split('\t')[2] for l in open(CERTIFIED).read().splitlines()[1:] if l.split('\t')[0] == i][0]
            method = 'ind_check'
        elif i in manual:
            cell, method = manual[i], 'manual'
        else:
            r = hl2_cell(c, a.secs, tmp)
            if r is None: sys.exit('machine %s: hl2 did not halt in %d s; decide the cell otherwise and pass --cell %s=<cell>' % (i, a.secs, i))
            if str(r[0]) != st: sys.exit('machine %s: hl2 steps %d differ from halters.txt %s' % (i, r[0], st))
            cell, method = r[1], 'hl2'
            if int(st) <= 2e10:
                p = plain_cell(c, int(st), tmp)
                if p is None or str(p[0]) != st or p[1] != cell: sys.exit('machine %s: plain simulation %s disagrees with hl2 %s' % (i, p, cell))
                method = 'hl2+plain'
        if cell not in u: sys.exit('machine %s: halt cell %s is not undefined in %s' % (i, cell, c))
        new.append([i, c, st, str(len(u)), ','.join(u), cell, a.sweep, a.detail, method])
        print('added', i, c, st, cell, method)
    if not new:
        print('nothing to add'); return
    rows = [[T[i][k] for k in COLS] for i in T] + new
    rows.sort(key=lambda r: int(r[2]))
    with open(TABLE, 'w') as o:
        o.write('\t'.join(COLS) + '\n')
        for r in rows: o.write('\t'.join(r) + '\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd')
    sp.add_parser('check')
    p = sp.add_parser('add')
    p.add_argument('--sweep', required=True)
    p.add_argument('--detail', default='')
    p.add_argument('--cell', action='append', default=[])
    p.add_argument('--secs', type=int, default=600)
    a = ap.parse_args()
    if a.cmd == 'add': return cmd_add(a)
    missing, bad = problems()
    for i in missing: print('MISSING from data/halters_multi_undefined.tsv: machine', i, read_halters()[i][0])
    for b in bad: print('BAD:', b)
    print('multi-undefined halters in table: %d' % len(read_table()))
    sys.exit(1 if (missing or bad) else 0)


if __name__ == '__main__':
    main()
