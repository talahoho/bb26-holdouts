"""Block macro machine, SEARCH side (used by repwl.py and block_cps.py; the checkers use their own macro_ref.py).

The tape is cut into blocks of b consecutive cells, the head starts at the left edge of block 0 (cell 0).  The macro
machine's symbols are the blocks (interned to ints, 0 = the all-blank block), its states are (q, e): q the machine state
and e = 0 if the head entered the current block through its LEFT edge (it was moving right), 1 if through its RIGHT edge.
One macro step runs the real machine inside the block until the head leaves it:
    halts            -> None            (the real machine reads a halting transition inside the block)
    never leaves     -> 'loop'          (a state repeats inside the block: the machine cycles there forever, no successor)
    leaves           -> (new block symbol, direction, new macro state)
Macro state number = 2*q + e; the start macro state is 0 (state A, entered from the left).
For b = 1 this is the plain machine (with a redundant e).
"""


class Macro:
    def __init__(self, T, b):
        self.T = T; self.b = b
        self.blocks = [(0,) * b]
        self.index = {self.blocks[0]: 0}
        self.cache = {}
        self.bound = 2 * b * 6 ** b + 2        # more steps than there are (state, position, block) triples: a cycle

    def intern(self, blk):
        j = self.index.get(blk)
        if j is None:
            j = len(self.blocks); self.blocks.append(blk); self.index[blk] = j
        return j

    def step(self, qs, sym):
        key = (qs, sym)
        if key in self.cache:
            return self.cache[key]
        q, e = qs >> 1, qs & 1
        cells = list(self.blocks[sym]); pos = 0 if e == 0 else self.b - 1
        res = 'loop'
        for _ in range(self.bound):
            r = self.T[(q, cells[pos])]
            if r is None:
                res = None; break
            w, d, q = r
            cells[pos] = w; pos += d
            if pos < 0 or pos >= self.b:
                res = (self.intern(tuple(cells)), d, 2 * q + (0 if d == 1 else 1)); break
        self.cache[key] = res
        return res

    def table(self):
        return [list(x) for x in self.blocks]
