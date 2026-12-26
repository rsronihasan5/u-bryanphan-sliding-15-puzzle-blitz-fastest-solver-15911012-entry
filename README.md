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

[![make.fun · u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/rsronihasan5/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012-entry/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/rsronihasan5/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012-entry/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
