"""Policy guards are tested without mutating GitHub or using credentials."""

import importlib.util
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "scripts/github_governance.py"
spec = importlib.util.spec_from_file_location("governance", path)
governance = importlib.util.module_from_spec(spec)
spec.loader.exec_module(governance)


def test_auto_merge_requires_all_mandatory_controls():
    assert not governance.mandatory_protection(None)
    assert not governance.mandatory_protection({"required_status_checks": None})
    complete = {
        "required_status_checks": {"strict": True, "contexts": ["quality", "security", "browser"]},
        "required_pull_request_reviews": {
            "required_approving_review_count": 1,
            "dismiss_stale_reviews": True,
            "require_code_owner_reviews": True,
        },
        "enforce_admins": {"enabled": True},
        "allow_force_pushes": {"enabled": False},
        "allow_deletions": {"enabled": False},
        "required_conversation_resolution": {"enabled": True},
    }
    assert governance.mandatory_protection(complete)
    for key in complete:
        incomplete = {k: v for k, v in complete.items() if k != key}
        assert not governance.mandatory_protection(incomplete), key


def test_requirement_traceability_and_no_self_dependencies():
    assert set(governance.REQUIREMENTS) == {package[0] for package in governance.PACKAGES}
    for key, (requirement, dependencies) in governance.REQUIREMENTS.items():
        assert "P1-" in requirement
        assert key not in dependencies.split(",")
