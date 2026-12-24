"""Basic checks for constellation.make_sky. Run: python3 test_constellation.py"""

from constellation import make_sky


def test_deterministic() -> None:
    assert make_sky("pudding") == make_sky("pudding")
    assert make_sky("pudding") != make_sky("caramel")


def test_dimensions() -> None:
    lines = make_sky("stars", width=40, height=10, stars=30).splitlines()
    assert len(lines) == 12  # 10 rows + 2 borders
    assert all(len(line) >= 42 for line in lines)


def test_pudding_star_present() -> None:
    assert "🍮" in make_sky("christmas")


def test_rejects_tiny_sky() -> None:
    try:
        make_sky("x", width=4, height=4)
    except ValueError:
        return
    raise AssertionError("expected ValueError for a too-small sky")


if __name__ == "__main__":
    test_deterministic()
    test_dimensions()
    test_pudding_star_present()
    test_rejects_tiny_sky()
    print("all tests passed ✨")
