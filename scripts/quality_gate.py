"""Local checks and a fail-closed pre-push guard; never pushes or merges."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from collections.abc import Callable

ROOT = Path(__file__).resolve().parents[1]
ZERO = "0" * 40
SHA = re.compile(r"^[0-9a-f]{40}$")
# Match only the two ecosystems configured in .github/dependabot.yml. This lets
# reviewed evidence be committed to an existing dependency PR without bypassing
# ref safety or granting that branch any merge authorization.
PREFIXES = (
    "feature/",
    "fix/",
    "security/",
    "refactor/",
    "docs/",
    "test/",
    "perf/",
    "dependabot/pip/",
    "dependabot/github_actions/",
)


def ancestor(remote: str, local: str, root: Path = ROOT) -> bool:
    result = subprocess.run(
        ["git", "merge-base", "--is-ancestor", remote, local], cwd=root, capture_output=True, check=False
    )
    return result.returncode == 0


def validate_push(lines: str, is_ancestor: Callable[[str, str], bool] = ancestor) -> list[str]:
    """Check Git pre-push protocol, including non-fast-forward and unknown ancestry."""
    errors: list[str] = []
    for line in lines.splitlines():
        fields = line.split()
        if len(fields) != 4:
            errors.append("malformed pre-push ref update")
            continue
        _local_ref, local_sha, target, remote_sha = fields
        if not SHA.fullmatch(local_sha) or not SHA.fullmatch(remote_sha):
            errors.append("invalid commit identifier in pre-push update")
            continue
        if target == "refs/heads/main":
            errors.append("direct pushes to main are forbidden; use a reviewed pull request")
        elif not target.startswith("refs/heads/") or not target.removeprefix("refs/heads/").startswith(
            PREFIXES
        ):
            errors.append(
                "only named development branches are allowed; releases require separate authorization"
            )
        if local_sha == ZERO:
            errors.append("branch/ref deletion pushes are forbidden")
        elif remote_sha != ZERO and not is_ancestor(remote_sha, local_sha):
            errors.append(
                "non-fast-forward or unverifiable ancestry refused; fetch and reconcile without force"
            )
    return errors


def quality_commands(python: str = sys.executable) -> list[list[str]]:
    return [
        [python, "-m", "pip", "check"],
        [python, "-m", "ruff", "format", "--check", "."],
        [python, "-m", "ruff", "check", "."],
        [python, "-m", "mypy"],
        [python, "-m", "pytest", "--cov", "--cov-report=term-missing"],
        [python, "-m", "bandit", "-r", "src", "-ll"],
        [python, "-m", "pip_audit", "-r", "requirements.lock"],
        [python, "scripts/validate_docs.py"],
        ["node", "--check", "src/quantaris/static/app.js"],
        [python, "scripts/benchmark.py"],
        [
            python,
            "scripts/benchmark_pipeline.py",
            "--seconds",
            "0.5",
            "--output",
            "evidence/local/pipeline-gate.json",
        ],
    ]


def run_quality(gitleaks: str | None = None, root: Path = ROOT) -> None:
    """Run meaningful checks; missing tools and any failed command stop the gate."""
    for command in quality_commands():
        print("Checking: " + " ".join(command), flush=True)
        subprocess.run(command, cwd=root, check=True)
    scanner = gitleaks or shutil.which("gitleaks")
    if not scanner or not Path(scanner).is_file():
        raise ValueError("verified Gitleaks binary missing; pass --gitleaks or install on PATH")
    subprocess.run(
        [str(Path(scanner).resolve()), "git", "--redact", "--no-banner", "--log-opts=--all"],
        cwd=root,
        check=True,
    )
    subprocess.run(
        [sys.executable, "scripts/scan_secrets.py", "--gitleaks", str(Path(scanner).resolve())],
        cwd=root,
        check=True,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pre-push", action="store_true")
    parser.add_argument("--gitleaks", help="Path to independently verified Gitleaks binary")
    args = parser.parse_args()
    try:
        if args.pre_push:
            errors = validate_push(sys.stdin.read())
            if errors:
                raise ValueError("; ".join(errors))
            if os.environ.get("QUANTARIS_PRE_PUSH_QUALITY") != "1":
                print("Push refs verified. Full local checks are opt-in: QUANTARIS_PRE_PUSH_QUALITY=1")
                return 0
        run_quality(args.gitleaks or os.environ.get("QUANTARIS_GITLEAKS_PATH"))
    except (ValueError, RuntimeError, OSError, subprocess.CalledProcessError) as error:
        print(f"Quality/push gate refused: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
