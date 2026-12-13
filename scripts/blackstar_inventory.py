#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import site
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

DEFAULT_ROOTS = ["/home", "/mnt", "/media", "/opt", "/srv"]
PROJECT_MARKERS = (
    ".git",
    "pyproject.toml",
    "setup.py",
    "requirements.txt",
    "package.json",
    "go.mod",
    "Cargo.toml",
    "pom.xml",
    "build.gradle",
    "build.gradle.kts",
)


@dataclass(frozen=True)
class Inventory:
    blackstar_named_dirs: int
    blackstar_paths: int
    project_roots: list[str]
    path_commands: list[str]
    python_packages: list[str]
    samples: list[str]


def _iter_paths(roots: Iterable[str]) -> Iterable[Path]:
    for root in roots:
        p = Path(root)
        if not p.exists() or not p.is_dir():
            continue
        yield p


def _safe_walk(root: Path) -> Iterable[tuple[str, list[str], list[str]]]:
    for dirpath, dirnames, filenames in os.walk(root, topdown=True, onerror=lambda _: None):
        # Skip heavy or transient folders to keep scans practical.
        blocked = {
            ".cache",
            ".npm",
            ".pnpm-store",
            "node_modules",
            "__pycache__",
            ".git",
            ".venv",
        }
        dirnames[:] = [d for d in dirnames if d not in blocked]
        yield dirpath, dirnames, filenames


def _contains_blackstar(path: str) -> bool:
    return "blackstar" in path.lower()


def _project_markers_present(dirpath: str, filenames: list[str], dirnames: list[str]) -> bool:
    names = set(filenames) | set(dirnames)
    return any(marker in names for marker in PROJECT_MARKERS)


def _dedupe_sorted(values: Iterable[str]) -> list[str]:
    return sorted(set(values))


def _commands_in_path() -> list[str]:
    found: set[str] = set()
    path_env = os.environ.get("PATH", "")
    for segment in path_env.split(":"):
        if not segment:
            continue
        p = Path(segment)
        if not p.exists() or not p.is_dir():
            continue
        try:
            for entry in p.iterdir():
                if _contains_blackstar(entry.name):
                    found.add(entry.name)
        except OSError:
            continue
    return sorted(found)


def _packages_from_pip(executable: str) -> list[str]:
    try:
        proc = subprocess.run(
            [executable, "-m", "pip", "list", "--format=json"],
            check=False,
            capture_output=True,
            text=True,
            timeout=20,
        )
        if proc.returncode != 0:
            return []
        payload = json.loads(proc.stdout)
        return sorted(item["name"] for item in payload if _contains_blackstar(item["name"]))
    except Exception:
        return []


def _packages_from_site() -> list[str]:
    names: set[str] = set()
    for site_dir in site.getsitepackages() + [site.getusersitepackages()]:
        p = Path(site_dir)
        if not p.exists() or not p.is_dir():
            continue
        try:
            for child in p.iterdir():
                if _contains_blackstar(child.name):
                    names.add(child.name)
        except OSError:
            continue
    return sorted(names)


def scan(roots: list[str], sample_limit: int) -> Inventory:
    blackstar_named_dirs = 0
    blackstar_paths = 0
    samples: list[str] = []
    project_roots: set[str] = set()

    for root in _iter_paths(roots):
        for dirpath, dirnames, filenames in _safe_walk(root):
            dirpath_obj = Path(dirpath)
            if _contains_blackstar(dirpath):
                blackstar_paths += 1
                if len(samples) < sample_limit:
                    samples.append(dirpath)

                if dirpath_obj.name.lower() == "blackstar":
                    blackstar_named_dirs += 1

                if _project_markers_present(dirpath, filenames, dirnames):
                    project_roots.add(dirpath)

            for dirname in dirnames:
                child = str(dirpath_obj / dirname)
                if _contains_blackstar(child):
                    blackstar_paths += 1
                    if len(samples) < sample_limit:
                        samples.append(child)
                    if dirname.lower() == "blackstar":
                        blackstar_named_dirs += 1

    path_commands = _commands_in_path()
    python_packages = _dedupe_sorted(_packages_from_site() + _packages_from_pip("python3"))

    venv_python = Path("/home/kark/blackstar/.venv/bin/python")
    if venv_python.exists():
        python_packages = _dedupe_sorted(
            python_packages + _packages_from_pip(str(venv_python))
        )

    return Inventory(
        blackstar_named_dirs=blackstar_named_dirs,
        blackstar_paths=blackstar_paths,
        project_roots=sorted(project_roots),
        path_commands=path_commands,
        python_packages=python_packages,
        samples=samples,
    )


def _print_human(inv: Inventory) -> None:
    print(f"blackstar_named_dirs: {inv.blackstar_named_dirs}")
    print(f"blackstar_paths: {inv.blackstar_paths}")
    print(f"project_roots: {len(inv.project_roots)}")
    for root in inv.project_roots:
        print(f"  - {root}")

    print(f"path_commands: {len(inv.path_commands)}")
    for cmd in inv.path_commands:
        print(f"  - {cmd}")

    print(f"python_packages: {len(inv.python_packages)}")
    for pkg in inv.python_packages:
        print(f"  - {pkg}")

    print(f"samples: {len(inv.samples)}")
    for path in inv.samples:
        print(f"  - {path}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Inventory Blackstar occurrences across mounted roots."
    )
    parser.add_argument(
        "--roots",
        nargs="+",
        default=DEFAULT_ROOTS,
        help="Roots to scan (default: /home /mnt /media /opt /srv)",
    )
    parser.add_argument(
        "--samples",
        type=int,
        default=40,
        help="Max sample paths to include in output.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit JSON output.",
    )

    args = parser.parse_args()
    inv = scan(args.roots, sample_limit=max(args.samples, 0))

    if args.json:
        print(json.dumps(inv.__dict__, indent=2, sort_keys=True))
    else:
        _print_human(inv)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
