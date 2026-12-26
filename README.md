# Sliding 15-Puzzle Blitz — exact solver

[![make.fun · u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/Rapisterr/sliding-15-puzzle-blitz-entry1/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/Rapisterr/sliding-15-puzzle-blitz-entry1/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

Entry for the make.fun bounty
[Sliding 15-Puzzle Blitz: Fastest Solver](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012).

`main.py` (Python 3.13, standard library only) reads 4x4 boards back
to back from stdin — 16 integers each, to end of file — and prints,
one per line, the minimum number of single-tile slides that solves
each board.

## Approach

**Additive pattern databases, precomputed.** Two divisions of the 15
tiles into three groups of five:

- A: `(1,2,3,4,8) (5,6,7,9,10) (11,12,13,14,15)`
- B: `(1,2,5,6,9) (3,4,7,8,12) (10,11,13,14,15)`

For one group, a table indexed by the five tile positions (four bits
each, 2^20 entries) stores the pattern-database value minus the
group's Manhattan distance. The pattern-database value is the fewest
moves of group tiles that bring the group home, minimised over the
blank position, computed offline by 0-1 BFS over the abstract state
space (group tiles + blank; sliding a group tile costs 1, any other
slide costs 0). The residual is always even and at most 10, so one
byte per entry is plenty. `make_tables.py` in this repo regenerates
the tables from scratch (slowly, in pure Python — the shipped tables
were produced by the same algorithm compiled, then embedded).

Summing the three disjoint groups' residuals and adding the full
Manhattan distance is an admissible heuristic. Reading the same
tables on the transposed board — the diagonal reflection, which
fixes the goal state — gives a second admissible reading per
division. The heuristic is the maximum of the four readings.

**Search.** A* over a bucket queue keyed by `(f, -g)`: among equal
`f` the deepest node expands first, which cuts expansions sharply on
the many `f == optimum` ties. The board is a single 64-bit integer
(one nibble per cell); each node carries the twelve group indices
and four reading residual sums, updated incrementally — sliding a
tile changes only the one group per reading that contains it.

The six tables (6 MiB raw) ship inside `main.py` as a zlib+base64
blob of about 619 KB, decoded once at startup. Whole repo is well
under the 1 MiB limit.

## Practice timings

Wall time per public practice file (10-13 boards each, Python start
and table load included), measured locally; all outputs match the
reference answers exactly, including the 60-move board in
`p5-longest`:

| file | wall |
| --- | --- |
| ex1-brief | 0.074 s |
| ex2-near | 0.074 s |
| p1-practice | 0.389 s |
| p2-practice | 0.449 s |
| p3-practice | 0.349 s |
| p4-practice | 0.488 s |
| p5-longest | 0.543 s |

## License

MIT — see `LICENSE`.
