# 64-Maze Blitz — fastest Python solver

Exact shortest-path solver for batches of grid mazes, written for the
make.fun bounty `u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142`.

## Run

The grader runs `python3 main.py` (Python 3.13, standard library only).
The program reads the batch from `/input/<id>.in` and writes one answer
per line to `/output/<id>.out`. Standard input/output are not used.

## Method

Two exact breadth-first searches, both layer by layer over a flat grid
padded with walls (no bounds checks, no row wrapping):

- **plain**: one search from `S`; visited cells are overwritten with `0`
  in the grid bytearray, distance is the layer count. Cheapest per cell.
- **bidir**: searches from `S` and from `E` at once, one layer each per
  round. Visited cells are marked `1` (from `S`) or `2` (from `E`);
  distances live in a sign-encoded list, so a cell the other side
  reached yields its distance directly. The smallest path length found
  over a whole round is the answer; a side whose frontier runs dry
  means `E` is unreachable.

Per maze, the cheaper search is picked from the Manhattan distance
between `S` and `E` and the number of open cells; a bounded flood fill
from `E` (under 128 cells) overrides the choice to bidir when `E` sits
in a tiny walled pocket, where plain would walk the whole open area.

## Local check

On this machine (CPython 3.12, solve-only CPU time, best of 7):

| input | this entry | plain BFS, reference-style |
| --- | --- | --- |
| practice test (40 mazes, ~212k cells) | ~20 ms | ~30 ms |
| 19 open 120x120 mazes | ~68 ms | ~79 ms |
| 10 serpentine 120x120 mazes | ~27 ms | ~26 ms |
| 10 perfect 120x120 mazes | ~15 ms | ~16 ms |

All 3 public examples match the reference outputs exactly, and the
solver agrees with an independent tuple-based BFS on 467 random mazes
of every shape (2x2 up to 120x120, corridors, pockets, dense walls,
perfect mazes).
