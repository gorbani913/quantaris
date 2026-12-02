"""Install the repository hook path without replacing an existing hook policy."""

from __future__ import annotations

import argparse
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def install(root: Path = ROOT) -> str:
    """Configure local Git hooks; refuse a conflicting existing installation."""
    discovered = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], cwd=root, capture_output=True, text=True, check=True
    ).stdout.strip()
    if Path(discovered).resolve() != root.resolve():
        raise ValueError("hook installer must target this repository root")
    current = subprocess.run(
        ["git", "config", "--get", "core.hooksPath"], cwd=root, capture_output=True, text=True, check=False
    )
    if current.returncode not in {0, 1}:
        raise RuntimeError("could not inspect existing hooks policy")
    if current.stdout.strip() not in {"", ".githooks"}:
        raise ValueError("existing core.hooksPath differs; refusing to replace a security control")
    hook = root / ".githooks/pre-push"
    if (
        (root / ".githooks").is_symlink()
        or hook.is_symlink()
        or not hook.resolve().is_relative_to(root.resolve())
    ):
        raise ValueError("hook symlink or path escape refused before permission changes")
    if not hook.is_file():
        raise ValueError("version-controlled pre-push hook is missing")
    hook.chmod(hook.stat().st_mode | 0o111)
    subprocess.run(["git", "config", "--local", "core.hooksPath", ".githooks"], cwd=root, check=True)
    installed = subprocess.run(
        ["git", "config", "--local", "--get", "core.hooksPath"],
        cwd=root,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    if installed != ".githooks":
        raise RuntimeError("hook installation did not verify")
    return installed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    print(f"Verified local core.hooksPath={install()}; this is not server branch protection")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
