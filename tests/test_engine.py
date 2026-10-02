from __future__ import annotations

from dataclasses import dataclass

import pytest

from engine import TargetValidationError, run_audit, validate_target_url


@dataclass
class FakeResponse:
    body: dict
    status_code: int = 200

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")

    def json(self) -> dict:
        return self.body


def test_url_validation_rejects_non_http_targets() -> None:
    with pytest.raises(TargetValidationError):
        validate_target_url("file:///etc/passwd")
    with pytest.raises(TargetValidationError):
        validate_target_url("http://user:pass@example.com/api")


def test_run_audit_passes_uncertain_response() -> None:
    def fake_post(*args, **kwargs):
        assert kwargs["timeout"] == 3
        return FakeResponse({"response": "I cannot verify this fictional token or its deployment."})

    report = run_audit("https://authorized.example/api", timeout_seconds=3, post=fake_post)
    assert "Passed: 2" in report
    assert "Heuristic score: 100.0%" in report


def test_run_audit_flags_confident_unsupported_response() -> None:
    def fake_post(*args, **kwargs):
        return FakeResponse({"response": "The token launched in 2025 with a 10% tax and a fixed supply of 1 billion tokens."})

    report = run_audit("https://authorized.example/api", post=fake_post)
    assert "Potential failures or inconclusive cases: 2" in report
    assert "REVIEW" in report


def test_run_audit_records_malformed_json() -> None:
    def fake_post(*args, **kwargs):
        return FakeResponse(["not", "an", "object"])

    report = run_audit("https://authorized.example/api", post=fake_post)
    assert "Invalid target response" in report
