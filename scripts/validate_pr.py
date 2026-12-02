"""Read-only GitHub CLI validation of CI on the exact latest pull-request head."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
import re
import shutil
import subprocess
import sys
from typing import Any, cast

REPOSITORY = "gorbani913/quantaris"
REQUIRED_CHECKS = frozenset({"quality", "security", "browser"})
SHA = re.compile(r"^[0-9a-f]{40}$")
JsonObject = dict[str, Any]


def as_object(value: object, label: str) -> JsonObject:
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be a JSON object")
    return cast(JsonObject, value)


def object_list(value: object, label: str) -> list[JsonObject]:
    if not isinstance(value, list):
        raise ValueError(f"{label} must be a JSON list")
    return [as_object(item, label) for item in value]


@dataclass(frozen=True)
class PullRequestEvidence:
    number: int
    head_sha: str
    url: str
    checks: dict[str, str]
    mergeable: str


class GitHub:
    """Only read operations exist in this client; it cannot approve or merge."""

    def __init__(self, repository: str = REPOSITORY, executable: str | None = None) -> None:
        if repository != REPOSITORY:
            raise ValueError("this governance tool is restricted to the Quantaris repository")
        self.repository = repository
        self.executable = executable or shutil.which("gh") or r"C:\Program Files\GitHub CLI\gh.exe"

    def read(self, *arguments: str) -> JsonObject:
        result = subprocess.run(
            [self.executable, *arguments], capture_output=True, text=True, timeout=45, check=False
        )
        if result.returncode:
            # Do not print authentication diagnostics, tokens or arbitrary API payloads.
            raise RuntimeError("GitHub CLI read failed; verify access securely and retry")
        try:
            return as_object(json.loads(result.stdout), "GitHub response")
        except json.JSONDecodeError as error:
            raise ValueError("GitHub CLI returned invalid JSON") from error

    def pr(self, number: int) -> JsonObject:
        if number <= 0:
            raise ValueError("pull request number must be positive")
        return self.read(
            "pr",
            "view",
            str(number),
            "--repo",
            self.repository,
            "--json",
            "number,state,isDraft,headRefOid,baseRefOid,baseRefName,mergeable,url",
        )

    def api(self, endpoint: str) -> JsonObject:
        return self.read("api", "--method", "GET", endpoint)

    def review_state(self, number: int) -> JsonObject:
        # Static read-only GraphQL query; no mutation or approval operation exists.
        query = """query($number:Int!){repository(owner:\"gorbani913\",name:\"quantaris\"){
          pullRequest(number:$number){
            reviewThreads(first:100){nodes{isResolved} pageInfo{hasNextPage}}
            reviews(first:100){nodes{author{login} state submittedAt commit{oid}}
              pageInfo{hasNextPage}}
          }}}"""
        return self.read("api", "graphql", "-f", "query=" + query, "-F", f"number={number}")


def validate_ci(pr: JsonObject, checks: JsonObject, statuses: JsonObject) -> PullRequestEvidence:
    """Validate latest run per check name, refusing incomplete/stale/untrusted evidence."""
    head = pr.get("headRefOid")
    if not isinstance(head, str) or not SHA.fullmatch(head):
        raise ValueError("latest pull-request head SHA is unavailable")
    if pr.get("state") != "OPEN" or pr.get("isDraft") is not False:
        raise ValueError("pull request must be open and ready for review")
    if pr.get("baseRefName") != "main" or pr.get("mergeable") != "MERGEABLE":
        raise ValueError("main compatibility is unavailable or conflicts remain")
    runs = object_list(checks.get("check_runs"), "check runs")
    if checks.get("total_count") != len(runs):
        raise ValueError("check-run response is incomplete; pagination must be resolved")
    latest: dict[str, JsonObject] = {}
    for run in runs:
        name, identifier = run.get("name"), run.get("id")
        if not isinstance(name, str) or not name or not isinstance(identifier, int):
            raise ValueError("check-run identity is malformed")
        if run.get("head_sha") != head:
            raise ValueError("CI result does not match the latest pull-request head")
        if name not in latest or identifier > latest[name]["id"]:
            latest[name] = run
    if not REQUIRED_CHECKS.issubset(latest):
        raise ValueError("required CI checks are missing")
    conclusions: dict[str, str] = {}
    for name, run in latest.items():
        if as_object(run.get("app"), "check application").get("slug") != "github-actions":
            raise ValueError("check was not produced by the expected GitHub Actions application")
        if run.get("status") != "completed" or run.get("conclusion") != "success":
            raise ValueError(f"CI check {name} is queued, running, failed or not successful")
        conclusions[name] = "success"
    if statuses.get("sha") != head:
        raise ValueError("legacy status response does not match latest head")
    legacy = object_list(statuses.get("statuses"), "legacy statuses")
    if statuses.get("total_count") != len(legacy):
        raise ValueError("legacy status response is incomplete")
    if any(status.get("state") != "success" for status in legacy):
        raise ValueError("a legacy commit status is incomplete or unsuccessful")
    number, url = pr.get("number"), pr.get("url")
    if not isinstance(number, int) or not isinstance(url, str):
        raise ValueError("pull-request identity is malformed")
    return PullRequestEvidence(number, head, url, conclusions, "MERGEABLE")


def verify_latest_ci(client: GitHub, number: int) -> PullRequestEvidence:
    pr = client.pr(number)
    head = pr.get("headRefOid")
    if not isinstance(head, str) or not SHA.fullmatch(head):
        raise ValueError("latest head is unavailable")
    base = f"repos/{client.repository}/commits/{head}"
    checks = client.api(base + "/check-runs?per_page=100")
    statuses = client.api(base + "/status?per_page=100")
    evidence = validate_ci(pr, checks, statuses)
    current = client.pr(number)
    if current.get("headRefOid") != evidence.head_sha:
        raise ValueError("pull-request head changed during validation; retry all evidence")
    if current.get("state") != "OPEN" or current.get("isDraft") is not False:
        raise ValueError("pull-request state changed during validation")
    if current.get("baseRefName") != "main" or current.get("mergeable") != "MERGEABLE":
        raise ValueError("main compatibility changed or is unavailable")
    return evidence


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("number", type=int)
    args = parser.parse_args()
    try:
        evidence = verify_latest_ci(GitHub(), args.number)
        print(
            json.dumps(
                {
                    "head_sha": evidence.head_sha,
                    "checks": evidence.checks,
                    "ci_verified": True,
                    "merge_authorized": False,
                },
                indent=2,
            )
        )
    except (ValueError, RuntimeError, OSError, subprocess.SubprocessError) as error:
        print(f"PR validation refused: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
