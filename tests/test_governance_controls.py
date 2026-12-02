"""Adversarial local governance checks: no GitHub mutations or real pushes."""

from copy import deepcopy
import os
from pathlib import Path
import shutil
import subprocess

import pytest

from scripts.install_hooks import install
from scripts.merge_gate import (
    append_audit,
    GitObjects,
    POLICY_PATH,
    digest,
    safe_path,
    verify_github_review_state,
    verify_owner_approval,
    verify_sensitive_approval,
    sensitive_paths,
    verify_review,
)
from scripts.quality_gate import ZERO, quality_commands, run_quality, validate_push
from scripts.validate_pr import GitHub, REPOSITORY, validate_ci, verify_latest_ci

HEAD, OLD = "a" * 40, "b" * 40


def update(target="refs/heads/feature/work", local=HEAD, remote=OLD):
    return f"refs/heads/feature/work {local} {target} {remote}\n"


def test_push_guard_permits_new_and_fast_forward_branches():
    assert validate_push(update(remote=ZERO), lambda _a, _b: False) == []
    seen = []
    assert validate_push(update(), lambda a, b: seen.append((a, b)) or True) == []
    assert seen == [(OLD, HEAD)]


DEPENDABOT_BRANCHES = (
    "dependabot/pip/websockets-gte-15-and-lt-18",
    "dependabot/github_actions/actions/checkout-7.0.1",
    "dependabot/github_actions/actions/setup-python-7.1.0",
    "dependabot/github_actions/actions/upload-artifact-7.0.2",
)


@pytest.mark.parametrize("branch", DEPENDABOT_BRANCHES)
def test_configured_dependabot_candidates_admit_new_and_fast_forward_evidence_commits(branch):
    target = "refs/heads/" + branch
    assert validate_push(update(target=target, remote=ZERO), lambda _old, _new: False) == []
    seen = []
    assert validate_push(update(target=target), lambda old, new: seen.append((old, new)) or True) == []
    assert seen == [(OLD, HEAD)]


@pytest.mark.parametrize("branch", DEPENDABOT_BRANCHES)
def test_dependabot_name_never_bypasses_deletion_or_ancestry_checks(branch):
    target = "refs/heads/" + branch
    assert "deletion" in ";".join(validate_push(update(target=target, local=ZERO), lambda _a, _b: True))
    assert "non-fast-forward" in ";".join(validate_push(update(target=target), lambda _a, _b: False))


@pytest.mark.parametrize(
    "target",
    [
        "refs/heads/dependabot/npm/package-1.0.0",
        "refs/heads/dependabot/docker/python-3.13",
        "refs/heads/dependabot/unknown/update",
        "refs/heads/dependabot/pip-pretender/update",
        "refs/heads/dependabot/github_actions-pretender/update",
        "refs/heads/dependabot/main",
        "refs/tags/dependabot/pip/version",
    ],
)
def test_dependabot_allowance_is_limited_to_configured_ecosystem_branch_prefixes(target):
    assert validate_push(update(target=target, remote=ZERO), lambda _a, _b: True)


def test_mixed_dependabot_push_refuses_main_unknown_deletion_and_non_fast_forward():
    allowed = update(target="refs/heads/" + DEPENDABOT_BRANCHES[0])
    refused = [
        update(target="refs/heads/main"),
        update(target="refs/heads/dependabot/npm/unknown"),
        update(target="refs/heads/" + DEPENDABOT_BRANCHES[1], local=ZERO),
    ]
    for line in refused:
        assert validate_push(allowed + line, lambda _a, _b: True)
    assert validate_push(allowed + update(target="refs/heads/feature/ordinary"), lambda _a, _b: False)


@pytest.mark.parametrize(
    "line",
    [
        update(target="refs/heads/main", remote=ZERO),
        update(local=ZERO),
        update(target="refs/tags/v1"),
        "broken",
        update(local="not-a-sha"),
        update(target="refs/heads/untracked-convention"),
    ],
)
def test_push_guard_refuses_main_deletion_tags_and_malformed_input(line):
    assert validate_push(line, lambda _a, _b: True)


def test_push_guard_refuses_force_or_unknown_remote_ancestry():
    assert "non-fast-forward" in validate_push(update(), lambda _a, _b: False)[0]
    assert validate_push(update() + update(target="refs/heads/main"), lambda _a, _b: True)


def test_hook_installer_verifies_path_and_preserves_conflicting_policy(tmp_path):
    subprocess.run(["git", "init", str(tmp_path)], capture_output=True, check=True)
    hooks = tmp_path / ".githooks"
    hooks.mkdir()
    (hooks / "pre-push").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    assert install(tmp_path) == ".githooks"
    assert install(tmp_path) == ".githooks"
    subprocess.run(
        ["git", "config", "--local", "core.hooksPath", "existing-security-hooks"], cwd=tmp_path, check=True
    )
    with pytest.raises(ValueError, match="existing core.hooksPath"):
        install(tmp_path)
    result = subprocess.run(
        ["git", "config", "--get", "core.hooksPath"], cwd=tmp_path, text=True, capture_output=True, check=True
    )
    assert result.stdout.strip() == "existing-security-hooks"


def test_real_git_hook_blocks_main_and_deletion_on_local_fixture_remote(tmp_path):
    """Run the shipped hook against an isolated bare local remote, never GitHub."""
    repository, remote = tmp_path / "checkout", tmp_path / "remote.git"
    repository.mkdir()
    subprocess.run(["git", "init", "--bare", str(remote)], capture_output=True, check=True)
    subprocess.run(["git", "init", "-b", "feature/guard", str(repository)], capture_output=True, check=True)
    for key, value in (("user.name", "Governance fixture"), ("user.email", "fixture@example.invalid")):
        subprocess.run(["git", "config", key, value], cwd=repository, check=True)
    source = Path(__file__).resolve().parents[1]
    (repository / "scripts").mkdir()
    for path in ("scripts/__init__.py", "scripts/quality_gate.py", ".githooks/pre-push"):
        destination = repository / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / path, destination)
    install(repository)
    (repository / "README.md").write_text("isolated hook fixture\n", encoding="utf-8")
    subprocess.run(["git", "add", "README.md"], cwd=repository, check=True)
    subprocess.run(["git", "commit", "-m", "fixture"], cwd=repository, capture_output=True, check=True)
    subprocess.run(["git", "remote", "add", "origin", str(remote)], cwd=repository, check=True)
    environment = {**os.environ, "QUANTARIS_PRE_PUSH_QUALITY": "0"}
    accepted = subprocess.run(
        ["git", "push", "origin", "feature/guard"],
        cwd=repository,
        capture_output=True,
        text=True,
        env=environment,
        check=False,
    )
    assert accepted.returncode == 0, accepted.stderr
    for refspec, message in (("HEAD:refs/heads/main", "main"), (":refs/heads/feature/guard", "deletion")):
        refused = subprocess.run(
            ["git", "push", "origin", refspec],
            cwd=repository,
            capture_output=True,
            text=True,
            env=environment,
            check=False,
        )
        assert refused.returncode != 0 and message in refused.stderr, refused.stderr
    missing = subprocess.run(
        ["git", "--git-dir", str(remote), "show-ref", "--verify", "refs/heads/main"],
        capture_output=True,
        check=False,
    )
    assert missing.returncode != 0


@pytest.mark.parametrize("escape", [False, True])
def test_installer_refuses_symlink_or_resolved_path_escape_before_chmod(tmp_path, monkeypatch, escape):
    subprocess.run(["git", "init", str(tmp_path)], capture_output=True, check=True)
    hook = tmp_path / ".githooks/pre-push"
    hook.parent.mkdir()
    hook.write_text("#!/bin/sh\n", encoding="utf-8")
    changed = []
    original_resolve, original_symlink = Path.resolve, Path.is_symlink
    if escape:
        monkeypatch.setattr(
            Path,
            "resolve",
            lambda path, *a, **kw: (
                tmp_path.parent / "outside-hook" if path == hook else original_resolve(path, *a, **kw)
            ),
        )
    else:
        monkeypatch.setattr(Path, "is_symlink", lambda path: True if path == hook else original_symlink(path))
    monkeypatch.setattr(Path, "chmod", lambda path, mode: changed.append(path))
    with pytest.raises(ValueError, match="symlink or path escape"):
        install(tmp_path)
    assert not changed
    configured = subprocess.run(
        ["git", "config", "--get", "core.hooksPath"], cwd=tmp_path, capture_output=True, check=False
    )
    assert configured.returncode == 1


def test_quality_gate_stops_at_failure_and_does_not_skip_format_types_or_scanners(monkeypatch):
    calls = []

    def fail(command, **kwargs):
        calls.append(command)
        raise subprocess.CalledProcessError(1, command)

    monkeypatch.setattr(subprocess, "run", fail)
    with pytest.raises(subprocess.CalledProcessError):
        run_quality()
    assert len(calls) == 1
    commands = quality_commands("python")
    assert ["python", "-m", "ruff", "format", "--check", "."] in commands
    assert ["python", "-m", "mypy"] in commands
    assert any("pip_audit" in command for command in commands)


def ci_fixture():
    pr = {
        "number": 11,
        "state": "OPEN",
        "isDraft": False,
        "headRefOid": HEAD,
        "baseRefName": "main",
        "mergeable": "MERGEABLE",
        "url": "https://github.com/gorbani913/quantaris/pull/11",
    }
    runs = [
        {
            "id": i,
            "name": name,
            "head_sha": HEAD,
            "status": "completed",
            "conclusion": "success",
            "app": {"slug": "github-actions"},
        }
        for i, name in enumerate(("quality", "security", "browser"), 1)
    ]
    return pr, {"total_count": 3, "check_runs": runs}, {"sha": HEAD, "total_count": 0, "statuses": []}


def test_ci_accepts_only_complete_latest_head_checks():
    assert validate_ci(*ci_fixture()).head_sha == HEAD


@pytest.mark.parametrize(
    "failure",
    [
        "missing",
        "queued",
        "running",
        "failure",
        "stale",
        "untrusted",
        "incomplete",
        "legacy",
        "draft",
        "conflict",
    ],
)
def test_ci_refuses_incomplete_stale_or_failed_checks(failure):
    pr, checks, statuses = ci_fixture()
    if failure == "missing":
        checks["check_runs"].pop()
        checks["total_count"] -= 1
    elif failure in {"queued", "running"}:
        checks["check_runs"][0]["status"] = failure
    elif failure == "failure":
        checks["check_runs"][0]["conclusion"] = "failure"
    elif failure == "stale":
        checks["check_runs"][0]["head_sha"] = OLD
    elif failure == "untrusted":
        checks["check_runs"][0]["app"]["slug"] = "unknown"
    elif failure == "incomplete":
        checks["total_count"] += 1
    elif failure == "legacy":
        statuses.update(total_count=1, statuses=[{"state": "pending"}])
    elif failure == "draft":
        pr["isDraft"] = True
    elif failure == "conflict":
        pr["mergeable"] = "CONFLICTING"
    with pytest.raises(ValueError):
        validate_ci(pr, checks, statuses)


def test_ci_uses_newest_attempt_and_refuses_head_race():
    pr, checks, statuses = ci_fixture()
    checks["check_runs"].append({**checks["check_runs"][0], "id": 100, "status": "queued"})
    checks["total_count"] = 4
    with pytest.raises(ValueError, match="queued"):
        validate_ci(pr, checks, statuses)

    class RacingGitHub(GitHub):
        def __init__(self):
            super().__init__()
            self.reads = 0

        def pr(self, number):
            self.reads += 1
            return {**pr, "headRefOid": HEAD if self.reads == 1 else OLD}

        def api(self, endpoint):
            return ci_fixture()[1] if "/check-runs" in endpoint else statuses

    with pytest.raises(ValueError, match="head changed"):
        verify_latest_ci(RacingGitHub(), 11)


class FixtureGit(GitObjects):
    def __init__(self):
        self.content = {
            "src/example.py": b"public_only=True\n",
            "pyproject.toml": b"[project]\n",
            POLICY_PATH: b"DRAFT: owner approval required\n",
            "docs/testing/review.md": b"Actual independent review report\n",
            "docs/testing/results.json": b'{"passed":true}\n',
        }
        self.revisions = {HEAD: dict(self.content), OLD: dict(self.content)}

    def files(self, revision):
        return list(self.revisions[revision])

    def blob(self, revision, path):
        return self.revisions[revision][safe_path(path)]

    def ancestor(self, before, after):
        return before == OLD and after == HEAD


def review_fixture(git):
    return {
        "schema_version": 1,
        "repository": REPOSITORY,
        "pull_request": 11,
        "reviewer_id": "actual-independent-process",
        "author_ids": ["actual-coding-process"],
        "independent": True,
        "reviewed_commit": OLD,
        "source_manifest": {
            path: digest(git.blob(HEAD, path)) for path in ("src/example.py", "pyproject.toml", POLICY_PATH)
        },
        "review_report": "docs/testing/review.md",
        "report_sha256": digest(git.content["docs/testing/review.md"]),
        "findings": [],
        "acceptance_criteria": [
            {"id": "P1-GOV-AC1", "status": "passed", "evidence": ["docs/testing/results.json"]}
        ],
        "security_attestation": {"no_unauthorized_secrets": True, "no_unresolved_high_risk": True},
    }


def test_source_review_provenance_accepts_unchanged_source_not_just_old_commit_label():
    git = FixtureGit()
    evidence = review_fixture(git)
    assert verify_review(evidence, HEAD, 11, git) == "actual-independent-process"
    git.revisions[OLD]["src/example.py"] = b"different old source\n"
    with pytest.raises(ValueError, match="claimed reviewed commit"):
        verify_review(evidence, HEAD, 11, git)


@pytest.mark.parametrize(
    "failure",
    [
        "self",
        "unattested",
        "wrong-pr",
        "missing-source",
        "stale-source",
        "stale-report",
        "high-open",
        "blocking-open",
        "no-resolution",
        "acceptance-blocked",
        "no-secrets",
    ],
)
def test_merge_review_refuses_missing_stale_self_or_blocked_evidence(failure):
    git = FixtureGit()
    evidence = review_fixture(git)
    if failure == "self":
        evidence["reviewer_id"] = evidence["author_ids"][0]
    elif failure == "unattested":
        evidence["independent"] = False
    elif failure == "wrong-pr":
        evidence["pull_request"] = 12
    elif failure == "missing-source":
        evidence["source_manifest"].pop("pyproject.toml")
    elif failure == "stale-source":
        git.revisions[HEAD]["src/example.py"] = b"new code\n"
    elif failure == "stale-report":
        evidence["report_sha256"] = "0" * 64
    elif failure in {"high-open", "blocking-open", "no-resolution"}:
        evidence["findings"] = [
            {
                "severity": "high" if failure == "high-open" else "medium",
                "blocking": failure != "high-open",
                "status": "resolved" if failure == "no-resolution" else "open",
                "resolution_evidence": [],
            }
        ]
    elif failure == "acceptance-blocked":
        evidence["acceptance_criteria"][0]["status"] = "blocked"
    elif failure == "no-secrets":
        evidence["security_attestation"]["no_unauthorized_secrets"] = False
    with pytest.raises(ValueError):
        verify_review(evidence, HEAD, 11, git)


def test_replacing_report_after_review_cannot_reuse_old_attestation():
    git = FixtureGit()
    evidence = review_fixture(git)
    git.revisions[HEAD]["docs/testing/review.md"] = b"replaced findings after review\n"
    evidence["report_sha256"] = digest(git.revisions[HEAD]["docs/testing/review.md"])
    with pytest.raises(ValueError, match="report was replaced"):
        verify_review(evidence, HEAD, 11, git)


@pytest.mark.parametrize(
    "removed", ["src/removed_security_control.py", "requirements.lock", "docs/engineering/MERGE_POLICY.md"]
)
def test_deleting_reviewed_source_or_policy_requires_renewed_review(removed):
    git = FixtureGit()
    evidence = review_fixture(git)
    git.revisions[OLD][removed] = b"reviewed control removed after review\n"
    with pytest.raises(ValueError, match="complete current"):
        verify_review(evidence, HEAD, 11, git)


def test_explicit_sha256_metadata_preserves_exact_source_validation():
    git = FixtureGit()
    evidence = review_fixture(git)
    evidence["source_manifest"] = {
        path: {"sha256": value} for path, value in evidence["source_manifest"].items()
    }
    assert verify_review(evidence, HEAD, 11, git) == "actual-independent-process"
    evidence["source_manifest"]["src/example.py"]["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="stale"):
        verify_review(evidence, HEAD, 11, git)
    evidence["source_manifest"]["src/example.py"] = {"sha256": "0" * 64, "ignore": True}
    with pytest.raises(ValueError, match="only sha256"):
        verify_review(evidence, HEAD, 11, git)


def approval_fixture():
    return {
        "user": {"login": "gorbani913", "type": "User"},
        "html_url": "https://github.com/gorbani913/quantaris/pull/11#issuecomment-123",
        "body": "APPROVE QUANTARIS MERGE POLICY SHA256 " + "c" * 64,
    }


def test_owner_approval_requires_actual_owner_and_exact_policy():
    verify_owner_approval(approval_fixture(), "c" * 64)
    for key, value in [
        ("user", {"login": "other", "type": "User"}),
        ("body", "looks good"),
        ("html_url", "https://example.com/forged"),
    ]:
        comment = deepcopy(approval_fixture())
        comment[key] = value
        with pytest.raises(ValueError):
            verify_owner_approval(comment, "c" * 64)
    with pytest.raises(ValueError):
        verify_owner_approval(approval_fixture(), "d" * 64)


def test_audit_records_refusals_and_cannot_target_repository_or_external_files(tmp_path):
    import json

    record = {"eligible": False, "merged": False, "reason": "policy unapproved"}
    append_audit(record, "evidence/governance/merge-decisions.jsonl", tmp_path)
    path = tmp_path / "evidence/governance/merge-decisions.jsonl"
    assert json.loads(path.read_text(encoding="utf-8")) == record
    append_audit(record, "evidence/governance/merge-decisions.jsonl", tmp_path)
    assert len(path.read_text(encoding="utf-8").splitlines()) == 2
    for forbidden in (
        "../outside.jsonl",
        "README.md",
        ".git/config",
        "evidence/governance/../../README.jsonl",
    ):
        with pytest.raises(ValueError):
            append_audit(record, forbidden, tmp_path)


@pytest.mark.parametrize(
    "path",
    [
        ".github/workflows/ci.yml",
        "scripts/merge_gate.py",
        ".githooks/pre-push",
        "src/quantaris/auth/token.py",
        "src/quantaris/risk.py",
        "src/quantaris/persistence.py",
        "docs/architecture/adr/0005.md",
        "pyproject.toml",
    ],
)
def test_generic_policy_approval_never_authorizes_sensitive_changes(path):
    assert sensitive_paths([path]) == [path]
    with pytest.raises(ValueError, match="exact PR/head"):
        verify_sensitive_approval(approval_fixture(), [path], 11, HEAD)
    comment = approval_fixture()
    comment["body"] += f"\nAPPROVE QUANTARIS SENSITIVE CHANGE PR 11 HEAD {HEAD}"
    verify_sensitive_approval(comment, [path], 11, HEAD)
    for number, head in ((12, HEAD), (11, OLD)):
        with pytest.raises(ValueError):
            verify_sensitive_approval(comment, [path], number, head)
    comment["user"]["login"] = "not-the-owner"
    with pytest.raises(ValueError):
        verify_sensitive_approval(comment, [path], 11, HEAD)


def test_ordinary_ui_style_change_requires_policy_but_no_separate_sensitive_approval():
    assert sensitive_paths(["src/quantaris/static/app.css"]) == []
    verify_sensitive_approval({}, ["src/quantaris/static/app.css"], 11, HEAD)


def test_git_source_and_sensitive_diff_use_unquoted_paths_and_preserve_renamed_deletion(tmp_path):
    def git(*arguments):
        return subprocess.run(
            ["git", *arguments], cwd=tmp_path, capture_output=True, text=True, check=True
        ).stdout.strip()

    git("init", "-b", "feature/path-fixture")
    git("config", "user.name", "Governance fixture")
    git("config", "user.email", "fixture@example.invalid")
    git("config", "core.quotepath", "true")
    old = tmp_path / ".github/workflows/initial.yml"
    old.parent.mkdir(parents=True)
    old.write_text("name: fixture\n", encoding="utf-8")
    git("add", ".")
    git("commit", "-m", "initial fixture")
    base = git("rev-parse", "HEAD")
    destination = tmp_path / "docs/ordinary.txt"
    destination.parent.mkdir()
    old.rename(destination)
    unusual = ".github/workflows/évil.yml"
    (tmp_path / unusual).write_text("name: new fixture\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-m", "rename and unicode fixture")
    head = git("rev-parse", "HEAD")
    objects = GitObjects(tmp_path)
    assert unusual in objects.files(head)
    changed = objects.changed_paths(base, head)
    assert {".github/workflows/initial.yml", unusual} <= set(sensitive_paths(changed))


def github_review_fixture():
    return {
        "data": {
            "repository": {
                "pullRequest": {
                    "reviewThreads": {"nodes": [], "pageInfo": {"hasNextPage": False}},
                    "reviews": {"nodes": [], "pageInfo": {"hasNextPage": False}},
                }
            }
        }
    }


def test_native_review_cannot_override_unresolved_github_threads_or_change_requests():
    verify_github_review_state(github_review_fixture())
    response = github_review_fixture()
    pr = response["data"]["repository"]["pullRequest"]
    pr["reviewThreads"]["nodes"] = [{"isResolved": False}]
    with pytest.raises(ValueError, match="unresolved"):
        verify_github_review_state(response)
    response = github_review_fixture()
    pr = response["data"]["repository"]["pullRequest"]
    pr["reviews"]["nodes"] = [
        {"author": {"login": "reviewer"}, "state": "CHANGES_REQUESTED", "submittedAt": "2026-12-01T00:00:00Z"}
    ]
    with pytest.raises(ValueError, match="changes-requested"):
        verify_github_review_state(response)
    pr["reviews"]["pageInfo"]["hasNextPage"] = True
    with pytest.raises(ValueError, match="incomplete"):
        verify_github_review_state(response)
