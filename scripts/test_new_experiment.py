"""Basic checks for new_experiment.py. Run: python3 scripts/test_new_experiment.py"""

from pathlib import Path
import tempfile

from new_experiment import (
    create_experiment,
    list_experiments,
    normalize_slug,
    to_module_name,
)


def test_slug_and_module_names() -> None:
    assert normalize_slug("  ASCII Clock! ") == "ascii-clock"
    assert to_module_name("ascii-clock") == "ascii_clock"
    assert to_module_name("2048-game") == "exp_2048_game"


def test_create_and_list_experiment() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        projects_dir = Path(tmp) / "projects"
        created = create_experiment(
            slug="Sample Toy",
            title="Sample Toy",
            exp_date="2026-12-26",
            projects_dir=projects_dir,
        )
        assert created.name == "2026-12-26-sample-toy"
        assert (created / "README.md").is_file()
        assert (created / "sample_toy.py").is_file()
        assert (created / "test_sample_toy.py").is_file()
        assert list_experiments(projects_dir) == ["2026-12-26-sample-toy"]


def test_dry_run_does_not_create_files() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        projects_dir = Path(tmp) / "projects"
        created = create_experiment(
            slug="preview-only",
            exp_date="2026-12-27",
            projects_dir=projects_dir,
            dry_run=True,
        )
        assert not created.exists()


def test_rejects_duplicate_folder() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        projects_dir = Path(tmp) / "projects"
        create_experiment("dup", exp_date="2026-12-26", projects_dir=projects_dir)
        try:
            create_experiment("dup", exp_date="2026-12-26", projects_dir=projects_dir)
        except FileExistsError:
            return
        raise AssertionError("expected FileExistsError for duplicate experiment folder")


if __name__ == "__main__":
    test_slug_and_module_names()
    test_create_and_list_experiment()
    test_dry_run_does_not_create_files()
    test_rejects_duplicate_folder()
    print("all tests passed")
