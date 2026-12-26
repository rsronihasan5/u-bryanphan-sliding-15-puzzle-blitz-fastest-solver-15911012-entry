"""Exact fastest solver for the 4x4 sliding 15-puzzle.

Method
------
For each board we run A* (bucket queue ordered by f, then by larger g)
with an admissible heuristic that is the maximum, over four divisions of
the 15 tiles into three disjoint groups of five, of the sum of three
additive pattern-database values.

A pattern table for one group of five tiles stores, for every placement
of those five tiles, the fewest moves of tiles of that group that bring
them home, minimised over the blank position (the blank is then free to
start wherever helps most, so the value never overestimates the group
moves still needed from the real board).  The three groups of a division
share no tile and every slide moves a tile of exactly one group, so the
sum over a division is a lower bound on the moves still needed; the
maximum of the four division sums is therefore also a lower bound.
A* keeps the best g known for every board it has generated and reopens
a board if it is reached more cheaply, so the first time the solved
board is taken from the queue its g is the exact minimum number of
slides.  Nothing is guessed: every answer is proven by that search.

The tables are kept in table.txt as base64 text of an xz stream.  Each
stored byte is a pattern value minus the Manhattan distance of its five
tiles, which makes the tables compress well; the program adds the
board's Manhattan distance back in.  A table is indexed directly by the
five tile positions packed four bits each, so a slide updates exactly
one index per division and costs one table reading per division.
"""

import base64
import lzma
import os
import sys

# Four divisions of the tiles into three disjoint groups of five.
DIVISIONS = (
    ((1, 2, 3, 5, 6), (4, 7, 8, 11, 12), (9, 10, 13, 14, 15)),
    ((1, 2, 5, 6, 9), (3, 4, 7, 8, 12), (10, 11, 13, 14, 15)),
    ((5, 9, 10, 13, 14), (1, 2, 3, 6, 7), (4, 8, 11, 12, 15)),
    ((2, 3, 4, 7, 8), (11, 12, 13, 14, 15), (1, 5, 6, 9, 10)),
)

TABLE_SIZE = 1 << 20  # 16 ** 5 placements of five tiles
GOAL = sum((i + 1) << (4 * i) for i in range(15))

# Neighbour cells of each cell, with the bit shift of that cell in the
# packed board (four bits per cell, tile number in each nibble).
NEIGHBOURS = []
for _cell in range(16):
    _r, _c = divmod(_cell, 4)
    _ns = []
    if _r > 0:
        _ns.append(_cell - 4)
    if _r < 3:
        _ns.append(_cell + 4)
    if _c > 0:
        _ns.append(_cell - 1)
    if _c < 3:
        _ns.append(_cell + 1)
    NEIGHBOURS.append(tuple((n, n << 2) for n in _ns))
NEIGHBOURS = tuple(NEIGHBOURS)


def load_tables():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "table.txt"), "rb") as fh:
        packed = b"".join(fh.read().split())
    raw = lzma.decompress(base64.b64decode(packed))
    view = memoryview(raw)
    return [view[i * TABLE_SIZE:(i + 1) * TABLE_SIZE] for i in range(12)]


TABLES = load_tables()

# Per tile, everything a slide of that tile needs, for each division:
# the shift of its group's index inside the division pack, the group's
# table, the shift of its own position inside that index, the combined
# shift for updating the pack, and finally the Manhattan-distance change
# for every (from, to) pair of cells.
INFO = [None] * 16
for _tile in range(1, 16):
    _fields = []
    for _di, _division in enumerate(DIVISIONS):
        for _gi, _group in enumerate(_division):
            if _tile in _group:
                _slot = _gi * 20
                _shift = 4 * _group.index(_tile)
                _fields += [_slot, TABLES[_di * 3 + _gi], _shift,
                            _slot + _shift]
    _gr, _gc = divmod(_tile - 1, 4)
    _dm = tuple(
        (abs(to // 4 - _gr) + abs(to % 4 - _gc))
        - (abs(frm // 4 - _gr) + abs(frm % 4 - _gc))
        for frm in range(16) for to in range(16)
    )
    INFO[_tile] = tuple(_fields) + (_dm,)


def solve(board):
    """Exact minimum number of slides for one board (16 ints, 0=blank)."""
    pos = [0] * 16
    for i, t in enumerate(board):
        pos[t] = i
    manh = 0
    for t in range(1, 16):
        p = pos[t]
        manh += abs(p // 4 - (t - 1) // 4) + abs(p % 4 - (t - 1) % 4)
    packs = [0, 0, 0, 0]
    hs = [manh, manh, manh, manh]
    for di, division in enumerate(DIVISIONS):
        for gi, group in enumerate(division):
            x = 0
            for j, t in enumerate(group):
                x |= pos[t] << (4 * j)
            packs[di] |= x << (gi * 20)
            hs[di] += TABLES[di * 3 + gi][x]
    h = max(hs)
    blank = pos[0]
    state = 0
    for i, t in enumerate(board):
        state |= t << (4 * i)
    if state == GOAL:
        return 0
    # Bucket queue: bucket index orders by f ascending, then g descending.
    buckets = [None] * (128 * 128)
    cur = h << 7
    buckets[cur] = [(0, state, blank, packs[0], packs[1], packs[2],
                     packs[3], hs[0], hs[1], hs[2], hs[3], -1)]
    best = {state: 0}
    best_get = best.get
    info = INFO
    neighbours = NEIGHBOURS
    while True:
        while not buckets[cur]:
            cur += 1
        g, state, blank, pa, pb, pc, pd, ha, hb, hc, hd, prev = \
            buckets[cur].pop()
        if best_get(state, 999) < g:
            continue
        if state == GOAL:
            return g
        ng = g + 1
        sh_blank = blank << 2
        for nb, sh_nb in neighbours[blank]:
            if nb == prev:
                continue
            tile = (state >> sh_nb) & 15
            ns = state ^ (tile << sh_nb) ^ (tile << sh_blank)
            if best_get(ns, 999) <= ng:
                continue
            (sa, ta, sha, csa, sb, tb, shb, csb,
             sc, tc, shc, csc, sd, td, shd, csd, dm_table) = info[tile]
            dm = dm_table[(nb << 4) + blank]
            delta = blank - nb
            oa = (pa >> sa) & 0xFFFFF
            na = oa + (delta << sha)
            ob = (pb >> sb) & 0xFFFFF
            nb2 = ob + (delta << shb)
            oc = (pc >> sc) & 0xFFFFF
            nc = oc + (delta << shc)
            od = (pd >> sd) & 0xFFFFF
            nd = od + (delta << shd)
            nha = ha + dm + ta[na] - ta[oa]
            nhb = hb + dm + tb[nb2] - tb[ob]
            nhc = hc + dm + tc[nc] - tc[oc]
            nhd = hd + dm + td[nd] - td[od]
            nh = nha
            if nhb > nh:
                nh = nhb
            if nhc > nh:
                nh = nhc
            if nhd > nh:
                nh = nhd
            best[ns] = ng
            b = ((ng + nh) << 7) - ng
            node = (ng, ns, nb, pa + (delta << csa), pb + (delta << csb),
                    pc + (delta << csc), pd + (delta << csd),
                    nha, nhb, nhc, nhd, blank)
            bucket = buckets[b]
            if bucket is None:
                buckets[b] = [node]
            else:
                bucket.append(node)
            if b < cur:
                cur = b


def main():
    in_dir = "/input"
    text = None
    out_path = None
    if os.path.isdir(in_dir):
        names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
        if names:
            with open(os.path.join(in_dir, names[0]), "r",
                      encoding="utf-8") as fh:
                text = fh.read()
            out_path = os.path.join(
                "/output", names[0][:-3] + ".out")
    if text is None:
        text = sys.stdin.read()
    nums = [int(x) for x in text.split()]
    answers = []
    for i in range(0, len(nums) - 15, 16):
        answers.append(str(solve(nums[i:i + 16])))
    out = "\n".join(answers)
    if out:
        out += "\n"
    if out_path is not None:
        os.makedirs("/output", exist_ok=True)
        with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(out)
    else:
        sys.stdout.write(out)


if __name__ == "__main__":
    main()
