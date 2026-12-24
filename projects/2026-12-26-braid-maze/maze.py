#!/usr/bin/env python3
"""Braid Maze: generate and solve a deterministic ASCII maze from any seed.

Uses randomized recursive backtracking to carve a perfect maze, then optionally
opens a small number of extra passages ("braids") so there can be multiple
routes. Breadth-first search (BFS) finds and overlays a shortest path from S to E.

Usage:
    python3 maze.py "daily-lab"
    python3 maze.py --width 15 --height 9 --braid 0.15 --solve "pudding"
"""

from __future__ import annotations

import argparse
from collections import deque
import hashlib
import random

Point = tuple[int, int]
DIRS: tuple[Point, ...] = ((1, 0), (-1, 0), (0, 1), (0, -1))


def generate_maze(
    seed: str = "daily-lab",
    width: int = 13,
    height: int = 7,
    braid: float = 0.1,
) -> list[list[str]]:
    """Return a character grid for a deterministic maze.

    ``width`` and ``height`` count logical cells; the rendered grid has size
    ``(2 * height + 1) x (2 * width + 1)``.
    """
    if width < 2 or height < 2:
        raise ValueError("width and height must be >= 2")
    if not (0.0 <= braid <= 1.0):
        raise ValueError("braid must be between 0.0 and 1.0")

    digest = hashlib.sha256(seed.encode("utf-8")).digest()
    rng = random.Random(int.from_bytes(digest[:8], "big"))

    rows = 2 * height + 1
    cols = 2 * width + 1
    grid = [["#" for _ in range(cols)] for _ in range(rows)]

    # Carve a perfect maze over logical cells via iterative DFS.
    visited = [[False] * width for _ in range(height)]
    stack: list[Point] = [(0, 0)]
    visited[0][0] = True
    grid[1][1] = " "

    while stack:
        cx, cy = stack[-1]
        neighbors: list[tuple[int, int]] = []
        for dx, dy in DIRS:
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < width and 0 <= ny < height and not visited[ny][nx]:
                neighbors.append((nx, ny))
        if not neighbors:
            stack.pop()
            continue
        nx, ny = rng.choice(neighbors)
        visited[ny][nx] = True
        grid[2 * ny + 1][2 * nx + 1] = " "
        grid[cy + ny + 1][cx + nx + 1] = " "
        stack.append((nx, ny))

    # Optionally knock down a fraction of interior walls to create loops.
    if braid > 0:
        interior_walls: list[Point] = []
        for y in range(1, rows - 1):
            for x in range(1, cols - 1):
                if grid[y][x] != "#":
                    continue
                horizontal = grid[y][x - 1] == " " and grid[y][x + 1] == " "
                vertical = grid[y - 1][x] == " " and grid[y + 1][x] == " "
                if horizontal or vertical:
                    interior_walls.append((x, y))
        rng.shuffle(interior_walls)
        for x, y in interior_walls[: int(len(interior_walls) * braid)]:
            grid[y][x] = " "

    grid[1][1] = "S"
    grid[rows - 2][cols - 2] = "E"
    return grid


def solve_maze(grid: list[list[str]]) -> list[Point]:
    """Return a shortest orthogonal path of (x, y) coordinates from S to E."""
    rows = len(grid)
    cols = len(grid[0])
    start: Point | None = None
    goal: Point | None = None
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch == "S":
                start = (x, y)
            elif ch == "E":
                goal = (x, y)
    if start is None or goal is None:
        raise ValueError("maze must contain both 'S' and 'E'")

    queue: deque[Point] = deque([start])
    parent: dict[Point, Point | None] = {start: None}
    while queue:
        cx, cy = queue.popleft()
        if (cx, cy) == goal:
            break
        for dx, dy in DIRS:
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < cols and 0 <= ny < rows and grid[ny][nx] != "#":
                if (nx, ny) not in parent:
                    parent[(nx, ny)] = (cx, cy)
                    queue.append((nx, ny))

    if goal not in parent:
        raise ValueError("maze has no valid path from 'S' to 'E'")

    path: list[Point] = []
    cur: Point | None = goal
    while cur is not None:
        path.append(cur)
        cur = parent[cur]
    path.reverse()
    return path


def render_maze(grid: list[list[str]], path: list[Point] | None = None) -> str:
    """Format a maze grid as printable ASCII, optionally overlaying a solution path."""
    canvas = [row[:] for row in grid]
    if path:
        for x, y in path:
            if canvas[y][x] == " ":
                canvas[y][x] = "·"
    return "\n".join("".join(row) for row in canvas)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", nargs="?", default="daily-lab",
                        help="seed text that determines the maze (default: daily-lab)")
    parser.add_argument("--width", type=int, default=13, help="number of cell columns")
    parser.add_argument("--height", type=int, default=7, help="number of cell rows")
    parser.add_argument("--braid", type=float, default=0.1,
                        help="fraction of interior walls to open (0.0 to 1.0)")
    parser.add_argument("--solve", action="store_true",
                        help="overlay a shortest BFS path from S to E")
    args = parser.parse_args()

    grid = generate_maze(args.seed, args.width, args.height, args.braid)
    path = solve_maze(grid) if args.solve else None
    print(render_maze(grid, path))
    if path is not None:
        print(f'seed: "{args.seed}" — shortest path length: {len(path) - 1} steps')
    else:
        print(f'seed: "{args.seed}" — pass --solve to reveal a shortest path')


if __name__ == "__main__":
    main()
