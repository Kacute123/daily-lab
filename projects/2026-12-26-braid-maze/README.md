# Braid Maze

Day 2 of daily-lab — 2026-12-26.

Generate a deterministic ASCII maze from any seed text, optionally open extra loops ("braids"), and overlay a shortest BFS path from `S` to `E`.

## Run it

```bash
python3 maze.py "daily-lab"
python3 maze.py --width 15 --height 9 --braid 0.15 --solve "pudding"
```

No dependencies; Python 3.9+ is enough.

## Test it

```bash
python3 test_maze.py
```

## How it works

1. The seed text is hashed with SHA-256 to seed a pseudorandom generator.
2. Iterative depth-first search (recursive backtracking) carves a perfect maze over the logical cell grid.
3. With `--braid` (0.0 to 1.0), a fraction of interior walls are removed to introduce loops and alternate routes.
4. With `--solve`, breadth-first search (BFS) finds and draws a shortest path using `·`.
