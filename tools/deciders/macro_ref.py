"""Block macro step, CHECKER side (used only by repwl_check.py and block_cps_check.py; no search imports it).

Cut the tape into blocks of b cells; the head starts on cell 0, the left edge of block 0.  A macro configuration has a
macro state (2*q + e, e = 0 if the head entered the block through its left edge, 1 through its right edge) and the
block under the head.  macro_step runs the real machine inside the block from the entry cell until the head leaves it.
Returns ('halt',), ('loop',) (a (state, position, block) triple repeated: the machine cycles inside the block and never
leaves, so there is no successor), or ('exit', new_block, direction, new_macro_state).
"""


def valid_table(blocks, b):
    if not blocks or any(len(x) != b or any((not isinstance(c, int)) or not 0 <= c <= 5 for c in x) for x in blocks):
        return False
    t = [tuple(x) for x in blocks]
    return len(set(t)) == len(t) and all(c == 0 for c in t[0])


def macro_step(T, b, qs, block):
    q, e = divmod(qs, 2)
    cells = list(block)
    pos = 0 if e == 0 else b - 1
    seen = set()
    while True:
        if pos < 0 or pos >= b:
            d = 1 if pos >= b else -1
            return ('exit', tuple(cells), d, 2 * q + (0 if d == 1 else 1))
        k = (q, pos, tuple(cells))
        if k in seen:
            return ('loop',)
        seen.add(k)
        r = T[(q, cells[pos])]
        if r is None:
            return ('halt',)
        w, d, q2 = r
        cells[pos] = w
        pos += d
        q = q2
