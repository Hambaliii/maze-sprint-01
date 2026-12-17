# maze-sprint-01 — fastest Python maze shortest path

[![make.fun bounty](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/Hambaliii/maze-sprint-01/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/Hambaliii/maze-sprint-01/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Bounty: https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447

## What it does

`main.py` reads the first `*.in` file from `MAKEFUN_INPUT_DIR` (default `/input`).
The file holds one or more mazes separated by blank lines; each maze is a grid of
`#` walls, `.` open cells, one `S` start and one `E` exit. For every maze it writes
the length of the shortest 4-directional path from `S` to `E` (or `-1` when no path
exists) as one line of the matching `*.out` file in `MAKEFUN_OUTPUT_DIR`
(default `/output`). Pure Python 3 standard library, no dependencies.

## How it works

Each maze is routed to one of four solvers by a cheap structural analysis, so the
fast path is always the one that fits the maze shape:

- **Chooser.** Mazes up to 2000 cells go straight to the unidirectional solver.
  Larger mazes first get a capped bidirectional flood (about a thousand cells):
  it resolves tiny-component `-1` cases and close-`E` cases immediately, and
  otherwise hands over to the full analysis. The maze is then packed into a
  Python big-int bitboard in one translated `int(..., 2)` call, and bit-parallel
  neighbour masks yield the fraction of degree-2 (corridor) cells.
- **Solver U — unidirectional level BFS** on a sentinel-padded byte grid. Wins on
  tree-like and corner-to-corner mazes, where bidirectional search wastes work
  exploring the far side's subtrees.
- **Solver B — bidirectional level BFS** with a single bytearray of side marks,
  always expanding the smaller frontier. Wins when `S` and `E` sit in open space
  with a short Manhattan distance.
- **Solver C — corridor Dijkstra.** When at least 98% of open cells are degree-2
  and there are at most 200 junctions, the maze collapses to a tiny junction
  graph; corridors are walked cell-by-cell to weight the edges, then Dijkstra
  runs over junctions only. Serpentines and single-path mazes finish in a
  fraction of the plain-BFS time.
- **Solver D — bitboard bidirectional BFS.** Whole frontiers advance with a few
  big-int shifts per level, meeting checks against the previous frontier avoid
  maintaining visited masks, and a popcount safeguard bails out to Solver B if
  the frontier stays narrow. A measured cost model (Manhattan distance × board
  bits vs. estimated visited cells) decides when D beats the cell solvers.

Correctness is guarded by fuzzing against an independent naive BFS oracle
(thousands of generated mazes: random walls, perfect and looped mazes,
serpentines, open grids, lattices, rooms, degenerate 1-row/1-column and
wrap/diagonal traps), plus byte-identical double runs.
