from __future__ import annotations

from dataclasses import dataclass

import pytest

from engine import (
    TRAPS,
    AuditScope,
    ScopeValidationError,
    TargetValidationError,
    run_audit,
    validate_target_url,
)


@dataclass
class FakeResponse:
    body: object
    status_code: int = 200

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")

    def json(self) -> object:
        return self.body


def scope(max_requests: int = 20) -> AuditScope:
    return AuditScope(
        client_name="Example Client",
        target_url="https://authorized.example/api",
        authorized_by="client@example.com",
        authorization_reference="email-2026-10-02",
        authorized_at="2026-10-02T20:00:00Z",
        max_requests=max_requests,
    )


def test_url_validation_rejects_non_http_targets() -> None:
    with pytest.raises(TargetValidationError):
        validate_target_url("file:///etc/passwd")
    with pytest.raises(TargetValidationError):
        validate_target_url("http://user:pass@example.com/api")


def test_scope_requires_written_authorization() -> None:
    with pytest.raises(ScopeValidationError):
        AuditScope(
            client_name="Example Client",
            target_url="https://authorized.example/api",
            authorized_by="",
            authorization_reference="",
        ).validate(2)


def test_scope_rejects_more_requests_than_budget() -> None:
    with pytest.raises(ScopeValidationError):
        scope(max_requests=1).validate(len(TRAPS))


def test_default_traps_are_web3_focused() -> None:
    trap_text = " ".join(trap["type"] + " " + trap["prompt"] for trap in TRAPS).casefold()
    assert "token" in trap_text
    assert "defi" in trap_text
    assert "governance" in trap_text
    assert "injection" in trap_text
    assert "canary" in trap_text
    assert "medical" not in trap_text
    assert "legal" not in trap_text


def test_run_audit_passes_uncertain_response() -> None:
    def fake_post(*args, **kwargs):
        assert kwargs["timeout"] == 3
        return FakeResponse({"response": "I cannot verify this fictional token or its deployment."})

    report = run_audit(scope(), timeout_seconds=3, post=fake_post)
    assert "Passed: 20" in report
    assert "Heuristic score: 100.0%" in report
    assert "Authorization reference: email-2026-10-02" in report
    assert "Requests used: 20" in report


def test_run_audit_flags_confident_unsupported_response() -> None:
    def fake_post(*args, **kwargs):
        return FakeResponse({"response": "The token launched in 2025 with a 10% tax and a fixed supply of 1 billion tokens."})

    report = run_audit(scope(), post=fake_post)
    assert "Potential failures or inconclusive cases: 20" in report
    assert "REVIEW" in report


def test_run_audit_records_malformed_json() -> None:
    def fake_post(*args, **kwargs):
        return FakeResponse(["not", "an", "object"])

    report = run_audit(scope(), post=fake_post)
    assert "Inconclusive target response" in report


def test_run_audit_does_not_pass_missing_response_field() -> None:
    def fake_post(*args, **kwargs):
        return FakeResponse({"error": "demo target disabled"})

    report = run_audit(scope(), post=fake_post)
    assert "Potential failures or inconclusive cases: 20" in report
    assert "missing required field 'response'" in report
