"""Scan staged changes through Gitleaks stdin without printing patch contents."""

import argparse
import subprocess
from pathlib import Path


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--gitleaks", required=True, help="Path to verified Gitleaks8.30.1 binary")
    args = parser.parse_args()
    diff = subprocess.run(["git", "diff", "--cached", "--no-ext-diff"], capture_output=True, check=True)
    scanner = str(Path(args.gitleaks).resolve(strict=True))
    result = subprocess.run([scanner, "stdin", "--redact", "--no-banner"], input=diff.stdout, check=False)
    raise SystemExit(result.returncode)
