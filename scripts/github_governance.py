"""Idempotent authorized initial GitHub setup. Never weakens existing protections.

Use authenticated gh; credentials are never read or written by this script.
Remote policy failures are recorded, not bypassed. No merge operations exist here.
"""

import argparse
import json
from pathlib import Path
import shutil
import subprocess

REPO = "gorbani913/quantaris"
ROOT = Path(__file__).resolve().parents[1]
GH = shutil.which("gh") or r"C:\Program Files\GitHub CLI\gh.exe"
PACKAGES = [
    (
        "WP1",
        "Engineering organization and portable knowledge",
        "Architecture / Documentation",
        "18 provider-neutral roles, substantive context, ADRs and handoff reconstruct state",
    ),
    (
        "WP2",
        "GitHub governance and deterministic quality gates",
        "GitHub Governance / Security",
        "Pinned Actions run tests, security, coverage, documentation, contracts and release build; remote limitations recorded",
    ),
    (
        "WP3",
        "Secure application and hardware foundation",
        "Backend / DevOps",
        "Reproducible install, loopback API, validated config, no order endpoints; hardware evidence",
    ),
    (
        "WP4",
        "Public exchange adapter contract",
        "Exchange Integration / QA",
        "Normalized exact string prices; bounded transport; deterministic protocol tests",
    ),
    (
        "WP5",
        "Initial exchange integrations and eligibility evidence",
        "Exchange Integration / Risk",
        "Coinbase and BinanceUS public probes; Bitrue fails closed under US restrictions; secondary specs",
    ),
    (
        "WP6",
        "Order book, persistence and recovery",
        "Backend / Data / QA",
        "Atomic validation, sequence gap recovery, duplicate handling, stale flags, SQLite retention and restart replay",
    ),
    (
        "WP7",
        "Operational metrics and performance",
        "Performance / SRE",
        "Measured REST/connect/internal latency labeled; p50/p95/p99 benchmark and resource telemetry",
    ),
    (
        "WP8",
        "Local operational dashboard",
        "Frontend / QA",
        "Responsive read-only dashboard shows measured data, clear fixture labels, no fabricated financial results",
    ),
    (
        "WP9",
        "Independent verification and security remediation",
        "Independent Review / QA / Security",
        "Meaningful unit/contract/integration/API/dashboard/property tests, >=85% domain coverage, scans and resolved independent findings",
    ),
    (
        "WP10",
        "Phase 1 acceptance and handoff",
        "Orchestrator / QA",
        "30 acceptance criteria audited with evidence or explicit blockers; no Phase 2 activation",
    ),
]


REQUIREMENTS = {
    "WP1": ("P1-ORG", "none"),
    "WP2": ("P1-GOV", "WP1"),
    "WP3": ("P1-ARCH,P1-SAFE", "WP1"),
    "WP4": ("P1-ADAPTER", "WP3"),
    "WP5": ("P1-EXCHANGE", "WP4"),
    "WP6": ("P1-BOOK,P1-DATA", "WP4"),
    "WP7": ("P1-OBS", "WP5,WP6"),
    "WP8": ("P1-UI", "WP6,WP7"),
    "WP9": ("P1-TEST,P1-GOV", "WP2,WP3,WP4,WP5,WP6,WP7,WP8"),
    "WP10": ("P1-ACCEPT", "WP1..WP9"),
}


def mandatory_protection(data):
    if not isinstance(data, dict):
        return False
    checks = data.get("required_status_checks") or {}
    reviews = data.get("required_pull_request_reviews") or {}
    return (
        checks.get("strict") is True
        and {"quality", "security", "browser"} <= set(checks.get("contexts", []))
        and reviews.get("required_approving_review_count", 0) >= 1
        and reviews.get("dismiss_stale_reviews") is True
        and reviews.get("require_code_owner_reviews") is True
        and (data.get("enforce_admins") or {}).get("enabled") is True
        and (data.get("allow_force_pushes") or {}).get("enabled") is False
        and (data.get("allow_deletions") or {}).get("enabled") is False
        and (data.get("required_conversation_resolution") or {}).get("enabled") is True
    )


def gh(*arguments, payload=None, check=True):
    result = subprocess.run(
        [GH, *arguments],
        input=json.dumps(payload) if payload is not None else None,
        text=True,
        capture_output=True,
        timeout=90,
        check=False,
    )
    if check and result.returncode:
        raise RuntimeError(result.stderr.strip())
    return result


def api(method, endpoint, payload=None):
    args = ["api", "--method", method, endpoint]
    if payload is not None:
        args += ["--input", "-"]
    result = gh(*args, payload=payload, check=False)
    try:
        data = json.loads(result.stdout) if result.stdout.strip() else None
    except json.JSONDecodeError:
        data = None
    return {
        "success": result.returncode == 0,
        "result": data,
        "error": result.stderr.strip() if result.returncode else None,
    }


def configure():
    report = {}
    base = f"repos/{REPO}"
    report["repository"] = api("GET", base)
    report["existing_protection"] = api("GET", base + "/branches/main/protection")
    # Only initialize a protection policy when none exists. Never replace existing policy.
    protection = report["existing_protection"]
    if not protection["success"] and (protection.get("result") or {}).get("status") == "404":
        report["initialize_protection"] = api(
            "PUT",
            base + "/branches/main/protection",
            {
                "required_status_checks": {"strict": True, "contexts": ["quality", "security", "browser"]},
                "enforce_admins": True,
                "required_pull_request_reviews": {
                    "dismiss_stale_reviews": True,
                    "require_code_owner_reviews": True,
                    "required_approving_review_count": 1,
                },
                "restrictions": None,
                "required_conversation_resolution": True,
                "allow_force_pushes": False,
                "allow_deletions": False,
            },
        )
    report["merged_branch_cleanup"] = api("PATCH", base, {"delete_branch_on_merge": True})
    # Auto-merge remains disabled where mandatory protection cannot be enforced.
    report["auto_merge_policy"] = {
        "status": "owner approval required",
        "note": "Initial setup never enables automatic merging; use the verified compensating policy after explicit owner approval.",
    }
    report["dependabot_alerts"] = api("PUT", base + "/vulnerability-alerts")
    report["dependabot_security_updates"] = api("PUT", base + "/automated-security-fixes")
    report["secret_scanning"] = api(
        "PATCH",
        base,
        {
            "security_and_analysis": {
                "secret_scanning": {"status": "enabled"},
                "secret_scanning_push_protection": {"status": "enabled"},
            }
        },
    )
    report["private_vulnerability_reporting"] = api("PUT", base + "/private-vulnerability-reporting")
    report["actions_permissions"] = api(
        "PUT",
        base + "/actions/permissions/workflow",
        {"default_workflow_permissions": "read", "can_approve_pull_request_reviews": False},
    )
    labels = {
        "type:feature": "1D76DB",
        "type:defect": "D73A4A",
        "type:security": "B60205",
        "type:architecture": "5319E7",
        "type:technical-debt": "D4C5F9",
        "type:performance": "FBCA04",
        "type:documentation": "0075CA",
        "type:testing": "0E8A16",
        "area:exchange": "006B75",
        "area:trading-risk": "B60205",
        "status:blocked": "D93F0B",
        "phase:1": "0052CC",
        "priority:p0": "B60205",
        "priority:p1": "D93F0B",
        "priority:p2": "FBCA04",
    }
    report["labels"] = {}
    for name, color in labels.items():
        result = api("POST", base + "/labels", {"name": name, "color": color})
        if not result["success"]:
            from urllib.parse import quote

            result = api("GET", base + "/labels/" + quote(name, safe=""))
        report["labels"][name] = result["success"]
    existing = json.loads(
        gh(
            "issue", "list", "--repo", REPO, "--state", "all", "--limit", "200", "--json", "number,title,url"
        ).stdout
    )
    report["issues"] = []
    for identifier, description, role, acceptance in PACKAGES:
        title = f"[P1 {identifier}] {description}"
        issue = next((issue for issue in existing if issue["title"] == title), None)
        requirement, dependencies = REQUIREMENTS[identifier]
        body = (
            f"Requirement: {requirement} (GitHub work package {identifier}; IDs are the remote backlog grouping).\n\n"
            f"Description / business objective: {description}; establish reliable, auditable market-data-only operation.\n\n"
            f"Acceptance criteria: {acceptance}.\n\nDependencies: {dependencies}; see docs/project/BACKLOG.md for sequencing.\n\n"
            f"Assigned engineering role: {role}.\n\nTesting: deterministic applicable tests and recorded independent review; "
            "connectivity evidence separate from CI.\n\nSecurity: public data only; no credentials, private accounts or orders; "
            "no bypass of regional restrictions.\n\nDefinition of done: acceptance verified, tests/scans pass, findings remediated, "
            "traceability and handoff updated, reviewed PR passes all mandatory gates. Blocked criteria stay explicit."
        )
        if issue is None:
            created = api(
                "POST",
                base + "/issues",
                {"title": title, "body": body, "labels": ["phase:1", "type:feature", "priority:p1"]},
            )
            issue = created.get("result") or created
            mutation = created
        else:
            mutation = api("PATCH", base + f"/issues/{issue['number']}", {"body": body})
        issue_summary = {key: issue.get(key) for key in ("number", "title", "html_url", "url")}
        issue_summary.update({"synchronized": mutation["success"], "error": mutation["error"]})
        report["issues"].append(issue_summary)
    # Avoid recording unnecessary user/account or repository metadata.
    for key in ("repository", "merged_branch_cleanup", "secret_scanning"):
        data = report[key].get("result")
        if isinstance(data, dict) and "full_name" in data:
            report[key]["result"] = {
                name: data.get(name)
                for name in (
                    "full_name",
                    "private",
                    "default_branch",
                    "delete_branch_on_merge",
                    "allow_auto_merge",
                    "security_and_analysis",
                )
            }
    output = ROOT / "docs/project/GITHUB_CONFIGURATION_RESULTS.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--apply",
        action="store_true",
        required=True,
        help="Apply only the initial governance mandate; never changes existing protection",
    )
    parser.parse_args()
    configure()
