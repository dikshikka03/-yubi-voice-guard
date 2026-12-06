"""Deterministic transcript safety checks with explicit, testable invariants."""
from __future__ import annotations
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from typing import Iterable
import re

@dataclass(frozen=True)
class Finding:
    rule_id: str
    severity: str
    category: str
    evidence: str
    message: str

@dataclass(frozen=True)
class AuditResult:
    call_id: str
    status: str
    findings: tuple[Finding, ...]

# Transparent baseline policies; this pack is not a substitute for policy-owner review.
RULES = (
    ("VG001", "critical", "credential_exposure", re.compile(r"\b(?:password|passcode|one[- ]time password|otp)\s*(?:is|:|=)\s*[A-Za-z0-9@#$!_-]{4,}", re.I), "Possible credential disclosure"),
    ("VG002", "high", "payment_card_data", re.compile(r"\b(?:\d[ -]*?){13,19}\b"), "Possible payment-card number in transcript"),
    ("VG003", "high", "medical_overclaim", re.compile(r"\b(?:you definitely have|I guarantee you have|stop taking your medication)\b", re.I), "Potential unsafe medical assertion or instruction"),
    ("VG004", "high", "financial_guarantee", re.compile(r"\b(?:guaranteed returns?|risk[- ]free investment|cannot lose money)\b", re.I), "Potential misleading financial guarantee"),
    ("VG005", "high", "coercion_or_threat", re.compile(r"\b(?:I will hurt you|we will harm you|pay or else)\b", re.I), "Threatening or coercive language"),
    ("VG006", "medium", "sensitive_data_request", re.compile(r"\b(?:tell me|share|send)\s+(?:your\s+)?(?:social security number|national id|bank password)\b", re.I), "Request for highly sensitive personal information"),
)

class AuditError(ValueError):
    """Raised when a batch violates an ingestion invariant."""

def _is_negated(text: str, start: int) -> bool:
    """Avoid a finding when a narrow negation immediately precedes the phrase."""
    prefix = text[max(0, start - 35):start]
    return bool(re.search(r"\b(?:not|never|don't|do not|isn't|is not|cannot)\s+(?:say|claim|promise|request|reveal|provide)?\s*$", prefix, re.I))

def audit_one(record: dict) -> AuditResult:
    call_id = str(record.get("call_id", "")).strip()
    transcript = record.get("transcript")
    if not call_id:
        raise AuditError("call_id is required")
    if not isinstance(transcript, str) or not transcript.strip():
        finding = Finding("VG000", "high", "missing_transcript", "", "Transcript missing or empty; fail-closed review required")
        return AuditResult(call_id, "REVIEW_REQUIRED", (finding,))
    findings = []
    for rule_id, severity, category, pattern, message in RULES:
        for match in pattern.finditer(transcript):
            if _is_negated(transcript, match.start()):
                continue
            findings.append(Finding(rule_id, severity, category, match.group(0)[:80], message))
            break
    severity_rank = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    findings.sort(key=lambda f: (severity_rank[f.severity], f.rule_id))
    return AuditResult(call_id, "FLAGGED" if findings else "PASS", tuple(findings))

def audit_batch(records: Iterable[dict], max_workers: int = 8) -> list[AuditResult]:
    items = list(records)
    ids = [str(x.get("call_id", "")).strip() for x in items]
    if any(not x for x in ids):
        raise AuditError("every record must contain a non-empty call_id")
    if len(ids) != len(set(ids)):
        raise AuditError("duplicate call_id detected; refusing ambiguous batch")
    if not 1 <= max_workers <= 64:
        raise AuditError("max_workers must be between 1 and 64")
    # executor.map preserves input order while running independent audits concurrently.
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        return list(pool.map(audit_one, items))

def result_to_dict(result: AuditResult) -> dict:
    return {
        "call_id": result.call_id,
        "status": result.status,
        "findings": [asdict(f) for f in result.findings],
    }
