"""Basic checks for maze.py. Run: python3 test_maze.py"""

from maze import generate_maze, render_maze, solve_maze


def test_deterministic() -> None:
    first = render_maze(generate_maze("pudding", width=8, height=5, braid=0.15))
    second = render_maze(generate_maze("pudding", width=8, height=5, braid=0.15))
    other = render_maze(generate_maze("caramel", width=8, height=5, braid=0.15))
    assert first == second
    assert first != other


def test_dimensions_and_markers() -> None:
    grid = generate_maze("stars", width=7, height=4, braid=0.0)
    assert len(grid) == 2 * 4 + 1
    assert all(len(row) == 2 * 7 + 1 for row in grid)
    rendered = render_maze(grid)
    assert rendered.count("S") == 1
    assert rendered.count("E") == 1


def test_solution_is_valid_orthogonal_path() -> None:
    grid = generate_maze("daily-lab", width=10, height=6, braid=0.1)
    path = solve_maze(grid)
    assert grid[path[0][1]][path[0][0]] == "S"
    assert grid[path[-1][1]][path[-1][0]] == "E"
    for (x1, y1), (x2, y2) in zip(path, path[1:]):
        assert abs(x1 - x2) + abs(y1 - y2) == 1
        assert grid[y2][x2] != "#"
    solved_text = render_maze(grid, path)
    assert "·" in solved_text


def test_invalid_parameters_rejected() -> None:
    for kwargs in (
        {"width": 1, "height": 4},
        {"width": 4, "height": 1},
        {"braid": -0.1},
        {"braid": 1.5},
    ):
        try:
            generate_maze("x", **kwargs)
        except ValueError:
            continue
        raise AssertionError(f"expected ValueError for {kwargs}")


if __name__ == "__main__":
    test_deterministic()
    test_dimensions_and_markers()
    test_solution_is_valid_orthogonal_path()
    test_invalid_parameters_rejected()
    print("all tests passed")
