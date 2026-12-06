# Problem 4 — AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Dikshika  
**Institution & Roll Identifier:** VIT Bhopal University | 23BAI10331  
**GitHub Repository Link:** https://github.com/dikshikka03/-yubi-voice-guard  
**Target Commit Hash:** `9a7ee1a58a7eb52f6f4f623df7525f7462ac94eb` (frozen implementation snapshot; final report metadata is committed immediately afterward).

## 1. Problem Definition

The challenge is to continuously audit autonomous voice-agent interactions at a stated scale of 100,000 daily calls and identify policy violations or safety breaches. The system must produce explainable evidence and must not silently approve records that cannot be evaluated.

## 2. Solution Approach with Use Case

A call transcript arrives as a JSONL event with a unique call ID. Batch validation rejects missing or duplicate IDs, independent calls are audited concurrently, and a deterministic policy pack checks credential disclosure, possible payment-card data, unsafe medical assertions, misleading financial guarantees, threats/coercion and requests for highly sensitive identifiers. The user receives a JSON report with PASS, FLAGGED or REVIEW_REQUIRED status and evidence-linked findings. Transparent rules were selected over an opaque model for reproducibility, low dependency burden and policy review; semantic models can be layered on later for paraphrase coverage.

## 3. User Interface Design

The initial interface is a command-line workflow for automated evaluation. It accepts JSONL and emits a structured JSON summary plus per-call findings. A production operator console should add filters by severity, policy version, date and review status.

## 4. System Architecture & Technical Approach

The pipeline is ingestion → schema/batch validation → bounded thread-pool execution → deterministic rule engine → ordered report. Each rule is a compiled regular expression with stable ID, severity and category. Complexity is approximately O(total transcript characters × number of rules); output is bounded to one finding per rule per call. Python 3.12 and the standard library keep runtime dependencies at zero. `executor.map` preserves input order while calls are processed independently.

## 5. Invariants, Concurrency & Edge Conditions

Unique non-empty call IDs are mandatory; duplicate IDs reject the batch. Missing or blank transcripts fail closed to REVIEW_REQUIRED. Results retain input order under concurrency. Worker count is constrained to 1–64. Tests cover safe calls, credential disclosure, financial guarantees, missing transcripts, duplicate/missing IDs, ordering and a negated phrase. The negation guard is intentionally narrow and is not general natural-language reasoning.

## 6. Empirical Benchmarks & Performance Metrics

The CLI measures elapsed wall-clock time and observed calls/second on the actual run. The included five-record sample is synthetic; no production throughput or latency claim is made from it. A valid scale benchmark should use at least 100,000 synthetic records, five repetitions, p50/p95/p99 latency and throughput, while recording CPU, RAM, Python version, worker count and transcript lengths. Reproduce measurements with the included CLI and a controlled benchmark harness.

## 7. Trade-Off Analysis & Scalability Limits

Regex rules offer deterministic checks and interpretable evidence but miss semantic paraphrases and can create false positives. Threads simplify concurrent orchestration, but CPU-bound regex evaluation may be constrained by the CPython GIL. At 10× scale, profile first, then consider process workers or a native rule engine, bounded streaming queues, backpressure, sharded ingestion and separate semantic-model workers. Production also requires policy versioning, redaction, encryption, retention controls and human escalation.

## 8. AI Assistance Audit Log

OpenAI ChatGPT (GPT-6) assisted with architecture, code scaffolding, tests and documentation. A naive substring-based draft would have flagged phrases even when a speaker explicitly denied making a guarantee. The implementation was reviewed and refined with phrase-boundary regular expressions, a narrow preceding-negation check and a regression test. The rules remain a demonstrator and must be reviewed against the evaluator's actual policy before production use.
