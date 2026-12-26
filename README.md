# Sliding 15-Puzzle Blitz: Fastest Solver

make.fun entry by @rsronihasan. `main.py` (Python standard library only)
reads the boards in `/input/<id>.in` and writes one exact minimum number
of slides per board to `/output/<id>.out`.

The solver is A* with an admissible heuristic: the maximum, over four
divisions of the tiles into three disjoint groups of five, of the sum of
additive pattern-database values for the groups. The pattern tables are
in `table.txt` (base64 text of an xz stream; each byte is a pattern value
minus the Manhattan distance of its five tiles). Every answer is proven
by the search itself; see the docstring in `main.py`.
