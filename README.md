# Yubi VoiceGuard — AI Voice Agent Safety & Invariant Verification

**Candidate:** Dikshika · **Roll:** 23BAI10331 · **Institution:** VIT Bhopal University  
**Problem:** 4 — AI Voice Agent Safety & Invariant Verification

VoiceGuard is a deterministic, explainable baseline that audits voice-agent transcript events for policy-sensitive patterns, emits evidence-linked findings, and processes independent calls concurrently. It is a safety gate and review aid—not a claim of complete semantic understanding or a replacement for human policy owners.

## Architecture

```text
JSONL call stream -> schema / batch guard -> concurrent audit workers
                                      -> deterministic rule engine
                                      -> ordered findings + status
                                      -> JSON report + operational metrics
```

- `src/voiceguard/engine.py`: result models, transparent rules, fail-closed missing-data handling, duplicate-ID rejection and bounded concurrency.
- `src/voiceguard/cli.py`: JSONL ingestion and report generation.
- `tests/`: unit, edge-case, ordering and invariant checks.
- `sample_data/`: synthetic examples only.

## Run

Requires Python 3.12.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -e .
python -m unittest discover -s tests -v
python -m voiceguard.cli sample_data/calls.jsonl
```

One-command container execution:

```bash
docker build -t yubi-voice-guard . && docker run --rm yubi-voice-guard
```

Optional: `python -m voiceguard.cli sample_data/calls.jsonl --workers 8 --output report.json`.

## Invariants

1. Every accepted call has a non-empty unique `call_id`; duplicate IDs reject the batch.
2. Missing/blank transcripts become `REVIEW_REQUIRED`, never silently pass.
3. A call is `FLAGGED` iff configured rules match; otherwise it is `PASS`.
4. Results preserve input order under parallel execution.
5. Worker count is bounded to 1–64; one finding per rule per call bounds report size.
6. Findings include rule ID, severity, category and matched evidence.

## Scope and limitations

The starter policy pack uses transparent regular expressions and a narrow negation guard. It can miss paraphrases, multilingual speech, sarcasm, speaker-attribution issues and harms absent from configured rules; it can also produce false positives. Production deployment needs versioned policy packs, jurisdictional review, transcription-confidence thresholds, human escalation, encrypted retention controls, signed audit logs, canary releases and a separately evaluated semantic classifier. Do not send raw payment or credential data to this demo.

## Performance

The CLI reports elapsed time and calls/second for the actual host and input. No benchmark number is hard-coded or claimed. The sample set is synthetic and too small for production capacity claims. For defensible capacity testing, run at least 100k synthetic calls, repeat five times, report p50/p95/p99 latency and throughput, and record CPU, RAM, Python version, worker count and transcript-length distribution. Threads demonstrate concurrent orchestration; regex work is CPU-bound under standard CPython, so process workers or a native engine may outperform at 10× scale. Profile before changing the runtime model.

## Security and operations

Treat transcripts as sensitive. This prototype includes matched evidence in its report; production should redact or hash evidence, encrypt storage, enforce access controls and define retention/deletion policies. Add rate limiting, bounded queues, backpressure, dead-letter handling and policy-version metadata before serving live traffic.
