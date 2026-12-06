from __future__ import annotations
import argparse
import json
import sys
import time
from pathlib import Path
from .engine import audit_batch, result_to_dict

def main() -> int:
    parser = argparse.ArgumentParser(description="Audit voice-agent transcripts for safety invariants")
    parser.add_argument("input", nargs="?", default="sample_data/calls.jsonl", help="JSONL input file")
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--output", help="Optional JSON output path")
    args = parser.parse_args()
    records = []
    with Path(args.input).open(encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            if line.strip():
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    parser.error(f"invalid JSON on line {line_no}: {exc}")
    start = time.perf_counter()
    results = audit_batch(records, args.workers)
    elapsed = time.perf_counter() - start
    payload = {
        "summary": {
            "total": len(results),
            "pass": sum(r.status == "PASS" for r in results),
            "flagged": sum(r.status == "FLAGGED" for r in results),
            "review_required": sum(r.status == "REVIEW_REQUIRED" for r in results),
            "elapsed_ms": round(elapsed * 1000, 3),
            "throughput_calls_per_second": round(len(results) / elapsed, 2) if elapsed else None,
        },
        "results": [result_to_dict(r) for r in results],
    }
    output = json.dumps(payload, indent=2)
    if args.output:
        Path(args.output).write_text(output + "\n", encoding="utf-8")
    print(output)
    return 0

if __name__ == "__main__":
    sys.exit(main())
