#!/usr/bin/env python3
"""Keep data/halters_multi_undefined.tsv complete: halters whose machine has two or more undefined transitions ('---').

A halter with k >= 2 undefined cells halts at exactly one of them; which one is not visible in the machine string.
This tool lists such halters that are missing from the table, and fills them in.

usage:
  multi_undefined_halters.py check                    exit 1 and list halters of data/halters.txt with >= 2 '---' not in the table,
                                                      and any table row that disagrees with halters.txt (run after every sweep)
  multi_undefined_halters.py md                       rewrite docs/MULTI_UNDEFINED_HALTERS.md from the table (add does this too)
  multi_undefined_halters.py add --sweep NAME [--detail TEXT] [--cell ID=A4 ...] [--secs 600]
                                                      determine the halting cell of every missing halter and append rows.
                                                      NAME = the sweep folder that found it (sweeps/NAME), or 'single-machine'.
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
TABLE = os.path.join(ROOT, 'data', 'halters_multi_undefined.tsv')
MDOC = os.path.join(ROOT, 'docs', 'MULTI_UNDEFINED_HALTERS.md')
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
        if i in manual:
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
    render_md()


def render_md():
    import collections
    T = sorted(read_table().values(), key=lambda r: int(r['steps']))
    by_sweep = collections.Counter(r['found_in_sweep'] for r in T)
    by_cell = collections.Counter(r['halt_cell'] for r in T)
    o = ['# Halters with two or more undefined transitions', '',
         'Generated by `tools/multi_undefined_halters.py md` from `data/halters_multi_undefined.tsv`; edit the table, not this file.', '',
         'A halter with k >= 2 `---` cells halts at exactly one of them. **Halt cell** = (state, symbol) of the halting transition, `A4` = row A (first row), symbol 4. '
         'Steps exclude the halting transition. Machine id = line number in the list.', '',
         '**%d halters** (%s). Halt cells: %s.' % (len(T), ', '.join('%s: %d' % kv for kv in sorted(by_sweep.items())),
                                                     ', '.join('%s %d' % kv for kv in sorted(by_cell.items()))), '',
         '| Machine | Machine code | Steps | Undefined cells | Halt cell | Found by sweep | Halt cell checked by |', '|---|---|---|---|---|---|---|']
    for r in T:
        o.append('| %s | `%s` | %s | %s | **%s** | %s | %s |' % (r['machine_id'], r['machine_code'], r['steps'], r['undefined_cells'], r['halt_cell'], r['found_in_sweep'], r['halt_cell_method']))
    o += ['', '## How the halt cell was determined', '',
          '* `hl2`: `tools/hl2.cpp` prints `haltq= halts=` (state, symbol of the halting transition) on a halt.',
          '* `plain`: `tools/fast2.c` prints `state` and `sym` at the halt (runs of up to about 2.7e10 steps).',
          '* `*-variant`: engine-independent check used where the first method did not finish or as a second opinion. Replace every `---` except the claimed halt cell by a defined transition; '
          'the variant must still halt at exactly the same step count (the replaced cells are never reached). Engines: `hl3` (B=2 r=4), `cascr`, `casc` (24x24), `acck` (b=4).',
          '* 299234 (1.48e16 steps): only `acck` finishes; the variant that keeps A4 undefined halts at the same step count, the one that keeps A5 undefined does not halt there.',
          '* Found-by sweep is taken from `sweeps/bmm_sweep/results/hits.tsv` and `sweeps/hlw_sweep/results/hits.tsv`; no halter of the earlier hashlife hunts (`sweeps/halter_sweeps`) has two undefined cells. '
          '299234 is an earlier single-machine result that neither sweep found (it is in both inputs).', '',
          '## Keeping this list current', '',
          'After any sweep that adds halters: `python3 tools/multi_undefined_halters.py check` (it fails and lists the halters with two or more `---` that are missing), '
          'then `python3 tools/multi_undefined_halters.py add --sweep <sweep folder name> --detail "<where in its results>"`, which finds the halt cell with hl2 (and plain simulation up to 2e10 steps) and rewrites the table and this page. '
          'Machines hl2 cannot finish: use a variant test and pass `--cell ID=A4`. `tests/run.py` fails while the table is incomplete.', '']
    open(MDOC, 'w').write('\n'.join(o))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd')
    sp.add_parser('check')
    sp.add_parser('md')
    p = sp.add_parser('add')
    p.add_argument('--sweep', required=True)
    p.add_argument('--detail', default='')
    p.add_argument('--cell', action='append', default=[])
    p.add_argument('--secs', type=int, default=600)
    a = ap.parse_args()
    if a.cmd == 'add': return cmd_add(a)
    if a.cmd == 'md': return render_md()
    missing, bad = problems()
    for i in missing: print('MISSING from data/halters_multi_undefined.tsv: machine', i, read_halters()[i][0])
    for b in bad: print('BAD:', b)
    print('multi-undefined halters in table: %d' % len(read_table()))
    sys.exit(1 if (missing or bad) else 0)


if __name__ == '__main__':
    main()
