"""Fail-closed eligibility audit. This script NEVER approves, merges or pushes."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
from typing import Any

from scripts.validate_pr import GitHub, REPOSITORY, SHA, as_object, object_list, verify_latest_ci

ROOT = Path(__file__).resolve().parents[1]
OWNER = "gorbani913"
POLICY_PATH = "docs/project/MERGE_POLICY_PROPOSAL.md"
CONFIG_PATHS = frozenset(
    {
        "pyproject.toml",
        "requirements.lock",
        ".env.example",
        ".gitignore",
        ".gitattributes",
        ".editorconfig",
        POLICY_PATH,
    }
)
SOURCE_PREFIXES = ("src/", "tests/", "scripts/", ".github/", ".githooks/")
POLICY_PREFIXES = (
    "docs/engineering/GITHUB_GOVERNANCE",
    "docs/engineering/MERGE_POLICY",
    "docs/engineering/QUALITY_GATES",
    "docs/engineering/CI_CD_ARCHITECTURE",
)
SENSITIVE_EXACT = frozenset(
    {
        "pyproject.toml",
        ".env.example",
        POLICY_PATH,
        "src/quantaris/config.py",
        "src/quantaris/domain.py",
        "src/quantaris/assets.py",
        "src/quantaris/api.py",
        "src/quantaris/runtime.py",
        "src/quantaris/persistence.py",
        "src/quantaris/catalog.py",
        "src/quantaris/schemas.py",
    }
)
SENSITIVE_PREFIXES = (
    ".github/",
    ".githooks/",
    "scripts/quality_gate",
    "scripts/merge_gate",
    "scripts/validate_pr",
    "scripts/install_hooks",
    "scripts/github_governance",
    "scripts/scan_secrets",
    "scripts/validate_docs",
    "docs/engineering/",
    "docs/architecture/",
    "docs/security/",
    "docs/risk/",
    "src/quantaris/risk",
    "src/quantaris/credential",
    "src/quantaris/auth",
    "src/quantaris/security",
    "src/quantaris/execution",
    "src/quantaris/order",
    "src/quantaris/trading",
)


def safe_path(path: str) -> str:
    value = PurePosixPath(path)
    if not path or "\\" in path or value.is_absolute() or ".." in value.parts or str(value) != path:
        raise ValueError("evidence path must be a canonical repository-relative path")
    return path


class GitObjects:
    def __init__(self, root: Path = ROOT) -> None:
        self.root = root

    def run(self, *arguments: str) -> bytes:
        result = subprocess.run(["git", *arguments], cwd=self.root, capture_output=True, check=False)
        if result.returncode:
            raise ValueError("required Git object is unavailable; fetch the exact head before validation")
        return result.stdout

    def blob(self, revision: str, path: str) -> bytes:
        if not SHA.fullmatch(revision):
            raise ValueError("invalid evidence revision")
        return self.run("show", f"{revision}:{safe_path(path)}")

    def files(self, revision: str) -> list[str]:
        if not SHA.fullmatch(revision):
            raise ValueError("invalid evidence revision")
        return [
            path.decode("utf-8")
            for path in self.run("ls-tree", "-r", "--name-only", "-z", revision).split(b"\0")
            if path
        ]

    def ancestor(self, before: str, after: str) -> bool:
        if not SHA.fullmatch(before) or not SHA.fullmatch(after):
            return False
        return (
            subprocess.run(
                ["git", "merge-base", "--is-ancestor", before, after],
                cwd=self.root,
                capture_output=True,
                check=False,
            ).returncode
            == 0
        )

    def changed_paths(self, base: str, head: str) -> list[str]:
        if not SHA.fullmatch(base) or not SHA.fullmatch(head):
            raise ValueError("exact base/head objects are required for change authorization")
        # Treat a rename as deletion+addition so moving out of a sensitive path cannot hide it.
        return [
            path.decode("utf-8")
            for path in self.run("diff", "--no-renames", "--name-only", "-z", f"{base}...{head}").split(b"\0")
            if path
        ]


def digest(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def source_paths(paths: list[str]) -> set[str]:
    return {
        path for path in paths if path in CONFIG_PATHS or path.startswith(SOURCE_PREFIXES + POLICY_PREFIXES)
    }


def verify_evidence_paths(value: object, head: str, git: GitObjects) -> None:
    if not isinstance(value, list) or not value:
        raise ValueError("nonempty committed evidence paths are required")
    for path in value:
        if not isinstance(path, str) or not git.blob(head, safe_path(path)).strip():
            raise ValueError("supporting evidence file is missing or empty")


def verify_review(evidence: dict[str, Any], head: str, number: int, git: GitObjects) -> str:
    """Validate explicit reviewer attestation and complete canonical source provenance."""
    if evidence.get("schema_version") != 1 or evidence.get("repository") != REPOSITORY:
        raise ValueError("review evidence schema/repository does not match")
    if evidence.get("pull_request") != number:
        raise ValueError("review evidence belongs to another pull request")
    reviewer, authors = evidence.get("reviewer_id"), evidence.get("author_ids")
    if (
        not isinstance(reviewer, str)
        or not reviewer
        or not isinstance(authors, list)
        or not authors
        or not all(isinstance(author, str) and author for author in authors)
        or reviewer in authors
        or evidence.get("independent") is not True
    ):
        raise ValueError("actual independent reviewer and distinct authors must be attested")
    reviewed = evidence.get("reviewed_commit")
    if not isinstance(reviewed, str) or not git.ancestor(reviewed, head):
        raise ValueError("reviewed revision is not an available ancestor of latest head")
    manifest = as_object(evidence.get("source_manifest"), "review source manifest")
    required = source_paths(git.files(head))
    if not required or set(manifest) != required or source_paths(git.files(reviewed)) != required:
        raise ValueError("review manifest must cover the complete current source/config/policy scope")
    for path, expected in manifest.items():
        if isinstance(expected, dict):
            if set(expected) != {"sha256"}:
                raise ValueError("review digest metadata must contain only sha256")
            expected = expected["sha256"]
        if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected):
            raise ValueError("review source digest is malformed")
        if digest(git.blob(head, path)) != expected:
            raise ValueError(f"review is stale for current source: {path}")
        if digest(git.blob(reviewed, path)) != expected:
            raise ValueError(f"source was not present in the claimed reviewed commit: {path}")
    report = evidence.get("review_report")
    if not isinstance(report, str) or digest(git.blob(head, report)) != evidence.get("report_sha256"):
        raise ValueError("independent review report provenance is missing or stale")
    if digest(git.blob(reviewed, report)) != evidence.get("report_sha256"):
        raise ValueError("report was replaced after the claimed independent review revision")
    for finding in object_list(evidence.get("findings"), "review findings"):
        if finding.get("severity") not in {"critical", "high", "medium", "low", "informational"}:
            raise ValueError("review finding severity is invalid")
        if not isinstance(finding.get("blocking"), bool) or finding.get("status") not in {"open", "resolved"}:
            raise ValueError("review finding blocking/status classification is missing")
        blocking = finding.get("blocking") is True or finding.get("severity") in {"critical", "high"}
        if blocking and (finding.get("status") != "resolved" or not finding.get("resolution_evidence")):
            raise ValueError("blocking/high-risk review finding lacks resolved evidence")
        if blocking:
            verify_evidence_paths(finding.get("resolution_evidence"), head, git)
    criteria = object_list(evidence.get("acceptance_criteria"), "acceptance criteria")
    if not criteria or any(
        item.get("status") != "passed" or not item.get("id") or not item.get("evidence") for item in criteria
    ):
        raise ValueError("relevant acceptance criteria are missing, blocked or unverified")
    for criterion in criteria:
        verify_evidence_paths(criterion.get("evidence"), head, git)
    security = as_object(evidence.get("security_attestation"), "security attestation")
    if (
        security.get("no_unauthorized_secrets") is not True
        or security.get("no_unresolved_high_risk") is not True
    ):
        raise ValueError("secret/high-risk security attestation is missing")
    return reviewer


def owner_comment_body(comment: dict[str, Any]) -> str:
    user = as_object(comment.get("user"), "approval author")
    body = comment.get("body")
    if (
        user.get("login") != OWNER
        or user.get("type") != "User"
        or not isinstance(body, str)
        or not re.fullmatch(
            r"https://github\.com/gorbani913/quantaris/(?:issues|pull)/[1-9][0-9]*#issuecomment-[1-9][0-9]*",
            str(comment.get("html_url", "")),
        )
    ):
        raise ValueError("actual repository-owner approval comment is absent")
    return body


def verify_owner_approval(comment: dict[str, Any], policy_sha256: str) -> None:
    """Only an actual owner-authored GitHub comment can approve the exact policy."""
    expected = f"APPROVE QUANTARIS MERGE POLICY SHA256 {policy_sha256}"
    if expected not in owner_comment_body(comment).splitlines():
        raise ValueError("explicit repository-owner approval of this exact policy is absent")


def sensitive_paths(paths: list[str]) -> list[str]:
    return sorted(path for path in paths if path in SENSITIVE_EXACT or path.startswith(SENSITIVE_PREFIXES))


def verify_sensitive_approval(comment: dict[str, Any], paths: list[str], number: int, head: str) -> None:
    if sensitive_paths(paths):
        expected = f"APPROVE QUANTARIS SENSITIVE CHANGE PR {number} HEAD {head}"
        if expected not in owner_comment_body(comment).splitlines():
            raise ValueError("sensitive paths require separate exact PR/head owner authorization")


def verify_github_review_state(response: dict[str, Any]) -> None:
    if response.get("errors"):
        raise ValueError("GitHub review/conversation evidence is unavailable")
    data = as_object(response.get("data"), "GraphQL data")
    repository = as_object(data.get("repository"), "repository")
    pr = as_object(repository.get("pullRequest"), "pull request")
    threads = as_object(pr.get("reviewThreads"), "review threads")
    reviews = as_object(pr.get("reviews"), "reviews")
    for connection in (threads, reviews):
        if as_object(connection.get("pageInfo"), "pagination").get("hasNextPage") is not False:
            raise ValueError("review/conversation response is incomplete")
    if any(thread.get("isResolved") is not True for thread in object_list(threads.get("nodes"), "threads")):
        raise ValueError("GitHub review conversations remain unresolved")
    latest: dict[str, dict[str, Any]] = {}
    for review in object_list(reviews.get("nodes"), "reviews"):
        author = as_object(review.get("author"), "review author").get("login")
        submitted = review.get("submittedAt")
        if not isinstance(author, str) or not isinstance(submitted, str):
            raise ValueError("GitHub review identity/date is unavailable")
        if review.get("state") not in {"APPROVED", "CHANGES_REQUESTED", "DISMISSED"}:
            continue
        if author not in latest or submitted > latest[author]["submittedAt"]:
            latest[author] = review
    if any(review.get("state") == "CHANGES_REQUESTED" for review in latest.values()):
        raise ValueError("a formal GitHub changes-requested review remains active")


def append_audit(record: dict[str, Any], path: str, root: Path = ROOT) -> None:
    if not path.startswith("evidence/governance/") or not path.endswith(".jsonl"):
        raise ValueError("audit must be a JSONL file under evidence/governance")
    destination = root / safe_path(path)
    if not destination.resolve().is_relative_to(root.resolve()):
        raise ValueError("audit destination must stay within this repository")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("a", encoding="utf-8") as output:
        output.write(json.dumps(record, sort_keys=True) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("number", type=int)
    parser.add_argument("--review-evidence", required=True, help="Committed JSON attestation path")
    parser.add_argument("--owner-policy-comment", type=int, help="Actual owner GitHub issue-comment ID")
    parser.add_argument(
        "--owner-change-comment", type=int, help="Owner comment binding sensitive changes to exact PR/head"
    )
    parser.add_argument("--audit-log", default="evidence/governance/merge-decisions.jsonl")
    args = parser.parse_args()
    audit: dict[str, Any] = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "repository": REPOSITORY,
        "pull_request": args.number,
        "tool": "scripts.merge_gate",
        "eligible": False,
        "merged": False,
        "head_sha": None,
        "owner_policy_approval_verified": False,
        "owner_policy_comment": args.owner_policy_comment,
    }
    exit_code = 0
    try:
        if args.owner_policy_comment is None:
            raise ValueError("merge policy remains unapproved; explicit owner approval is required")
        client, git = GitHub(), GitObjects()
        ci = verify_latest_ci(client, args.number)
        audit["head_sha"] = ci.head_sha
        review = as_object(json.loads(git.blob(ci.head_sha, args.review_evidence)), "review evidence")
        reviewer = verify_review(review, ci.head_sha, args.number, git)
        verify_github_review_state(client.review_state(args.number))
        policy = digest(git.blob(ci.head_sha, POLICY_PATH))
        comment = client.api(f"repos/{REPOSITORY}/issues/comments/{args.owner_policy_comment}")
        verify_owner_approval(comment, policy)
        audit["owner_policy_approval_verified"] = True
        current = client.pr(args.number)
        base = current.get("baseRefOid")
        if not isinstance(base, str):
            raise ValueError("latest main base object unavailable for sensitive-change audit")
        changed = git.changed_paths(base, ci.head_sha)
        sensitive = sensitive_paths(changed)
        if sensitive:
            change_comment = (
                client.api(f"repos/{REPOSITORY}/issues/comments/{args.owner_change_comment}")
                if args.owner_change_comment
                else comment
            )
            verify_sensitive_approval(change_comment, changed, args.number, ci.head_sha)
        audit["sensitive_paths"] = sensitive
        audit["sensitive_change_approval_verified"] = bool(sensitive)
        audit["owner_change_comment"] = (
            (args.owner_change_comment or args.owner_policy_comment) if sensitive else None
        )
        final = client.pr(args.number)
        if final.get("headRefOid") != ci.head_sha or final.get("baseRefOid") != base:
            raise ValueError("head changed after review/policy validation; retry all gates")
        if (
            final.get("state") != "OPEN"
            or final.get("isDraft") is not False
            or final.get("baseRefName") != "main"
            or final.get("mergeable") != "MERGEABLE"
        ):
            raise ValueError("pull-request state/main compatibility changed before eligibility decision")
        if (
            final.get("state") != "OPEN"
            or final.get("isDraft") is not False
            or final.get("baseRefName") != "main"
            or final.get("mergeable") != "MERGEABLE"
        ):
            raise ValueError("pull-request state/main compatibility changed before eligibility decision")
        audit.update(
            {
                "eligible": True,
                "reviewer_id": reviewer,
                "policy_sha256": policy,
                "warning": "local attestation/control; not server branch protection",
            }
        )
    except (ValueError, RuntimeError, OSError, subprocess.SubprocessError) as error:
        print(f"Merge gate refused: {error}", file=sys.stderr)
        audit["reason"] = str(error)
        exit_code = 1
    try:
        append_audit(audit, args.audit_log)
    except (ValueError, OSError) as error:
        print(f"Merge gate refused: could not persist audit: {error}", file=sys.stderr)
        return 1
    if exit_code == 0:
        print(json.dumps(audit, indent=2))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
