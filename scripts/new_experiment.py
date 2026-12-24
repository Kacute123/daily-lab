#!/usr/bin/env python3
"""Scaffold a new dated experiment folder under projects/ or list existing ones.

Usage:
    python3 scripts/new_experiment.py --list
    python3 scripts/new_experiment.py ascii-clock --title "ASCII Clock"
    python3 scripts/new_experiment.py ascii-clock --date 2026-12-26 --dry-run
"""

from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path
import re

REPO_ROOT = Path(__file__).resolve().parent.parent
PROJECTS_DIR = REPO_ROOT / "projects"


def normalize_slug(raw: str) -> str:
    """Convert a project name into a clean lowercase kebab-case slug."""
    slug = re.sub(r"[^a-z0-9]+", "-", raw.strip().lower()).strip("-")
    if not slug:
        raise ValueError("slug must contain at least one letter or digit")
    return slug


def to_module_name(slug: str) -> str:
    """Convert a kebab-case slug into a valid Python module name."""
    name = slug.replace("-", "_")
    if name[0].isdigit():
        name = f"exp_{name}"
    return name


def list_experiments(projects_dir: Path = PROJECTS_DIR) -> list[str]:
    """Return sorted names of experiment directories inside projects_dir."""
    if not projects_dir.exists():
        return []
    return sorted(
        entry.name
        for entry in projects_dir.iterdir()
        if entry.is_dir() and not entry.name.startswith(".")
    )


def build_files(slug: str, title: str, exp_date: str) -> dict[str, str]:
    """Return relative filename -> file content for a new experiment."""
    module = to_module_name(slug)
    readme = (
        f"# {title}\n"
        "\n"
        f"daily-lab experiment — {exp_date}.\n"
        "\n"
        "Short description of what this experiment does.\n"
        "\n"
        "## Run it\n"
        "\n"
        "```bash\n"
        f"python3 {module}.py\n"
        "```\n"
        "\n"
        "No dependencies; Python 3.9+ is enough.\n"
        "\n"
        "## Test it\n"
        "\n"
        "```bash\n"
        f"python3 test_{module}.py\n"
        "```\n"
        "\n"
        "## How it works\n"
        "\n"
        "Explain the core idea or inspiration here.\n"
    )
    script = (
        "#!/usr/bin/env python3\n"
        f'"""{title}: brief one-line description."""\n'
        "\n"
        "from __future__ import annotations\n"
        "\n"
        "\n"
        "def run() -> str:\n"
        f'    """Return the main output for {title}."""\n'
        f'    return "Hello from {title}!"\n'
        "\n"
        "\n"
        "def main() -> None:\n"
        "    print(run())\n"
        "\n"
        "\n"
        'if __name__ == "__main__":\n'
        "    main()\n"
    )
    test = (
        f'"""Basic checks for {module}.run. Run: python3 test_{module}.py"""\n'
        "\n"
        f"from {module} import run\n"
        "\n"
        "\n"
        "def test_run_returns_nonempty_text() -> None:\n"
        "    output = run()\n"
        "    assert isinstance(output, str) and len(output) > 0\n"
        "\n"
        "\n"
        'if __name__ == "__main__":\n'
        "    test_run_returns_nonempty_text()\n"
        '    print("all tests passed")\n'
    )
    return {
        "README.md": readme,
        f"{module}.py": script,
        f"test_{module}.py": test,
    }


def create_experiment(
    slug: str,
    title: str | None = None,
    exp_date: str | None = None,
    projects_dir: Path = PROJECTS_DIR,
    dry_run: bool = False,
) -> Path:
    """Create a dated experiment folder with starter files and return its path."""
    clean_slug = normalize_slug(slug)
    chosen_date = exp_date or date.today().isoformat()
    date.fromisoformat(chosen_date)  # validate YYYY-MM-DD
    chosen_title = title or clean_slug.replace("-", " ").title()

    target_dir = projects_dir / f"{chosen_date}-{clean_slug}"
    if target_dir.exists():
        raise FileExistsError(f"experiment folder already exists: {target_dir}")

    files = build_files(clean_slug, chosen_title, chosen_date)
    if not dry_run:
        target_dir.mkdir(parents=True, exist_ok=False)
        for filename, content in files.items():
            (target_dir / filename).write_text(content, encoding="utf-8")
    return target_dir


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slug", nargs="?", help="short experiment name (e.g. ascii-clock)")
    parser.add_argument("--title", help="human-readable title for README and docstring")
    parser.add_argument("--date", help="date prefix in YYYY-MM-DD format (default: today)")
    parser.add_argument("--list", action="store_true", help="list existing experiments")
    parser.add_argument("--dry-run", action="store_true", help="preview path without writing files")
    args = parser.parse_args()

    if args.list:
        experiments = list_experiments()
        if not experiments:
            print("No experiments found.")
            return
        for name in experiments:
            print(name)
        return

    if not args.slug:
        parser.error("provide a slug, or pass --list to view existing experiments")

    target = create_experiment(
        slug=args.slug,
        title=args.title,
        exp_date=args.date,
        dry_run=args.dry_run,
    )
    prefix = "[dry-run] Would create" if args.dry_run else "Created"
    print(f"{prefix} {target.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
