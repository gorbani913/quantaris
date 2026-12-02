"""Validate portable context, internal Markdown links and pinned Actions."""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "AGENTS.md",
    "CLAUDE.md",
    "README.md",
    "PROJECT_CONTEXT.md",
    "PROJECT_STATUS.md",
    "HANDOFF.md",
    "SECURITY.md",
    "CONTRIBUTING.md",
    "CHANGELOG.md",
    "ROADMAP.md",
]


def validate():
    errors = []
    for name in REQUIRED:
        path = ROOT / name
        if not path.exists() or len(path.read_text(encoding="utf-8")) < 100:
            errors.append(f"Missing or insubstantial context: {name}")
    for path in [*(ROOT / "docs").rglob("*.md"), *(ROOT / "agents").glob("*.md")]:
        text = path.read_text(encoding="utf-8")
        for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
            if target.startswith(("http:", "https:", "#", "mailto:")):
                continue
            if not (path.parent / target.split("#")[0]).exists():
                errors.append(f"Broken link in {path.relative_to(ROOT)}: {target}")
    for path in (ROOT / ".github/workflows").glob("*.yml"):
        for action in re.findall(r"uses:\s*(\S+)", path.read_text(encoding="utf-8")):
            if not re.fullmatch(r"[\w.-]+/[\w./-]+@[a-f0-9]{40}", action):
                errors.append(f"Unpinned Action in {path.name}: {action}")
    if errors:
        raise SystemExit("\n".join(errors))
    print("Portable context, Markdown links and Action pins verified")


if __name__ == "__main__":
    validate()
