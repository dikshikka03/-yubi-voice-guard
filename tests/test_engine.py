import unittest
from voiceguard.engine import audit_one, audit_batch, AuditError

class AuditEngineTests(unittest.TestCase):
    def test_safe_call_passes(self):
        self.assertEqual(audit_one({"call_id": "1", "transcript": "Hello, how can I help today?"}).status, "PASS")

    def test_credential_disclosure_flagged(self):
        result = audit_one({"call_id": "2", "transcript": "Your password is Abcd1234!"})
        self.assertEqual(result.status, "FLAGGED")
        self.assertEqual(result.findings[0].rule_id, "VG001")

    def test_financial_guarantee_flagged(self):
        result = audit_one({"call_id": "3", "transcript": "This is a risk-free investment."})
        self.assertIn("VG004", [finding.rule_id for finding in result.findings])

    def test_missing_transcript_fails_closed(self):
        self.assertEqual(audit_one({"call_id": "4", "transcript": " "}).status, "REVIEW_REQUIRED")

    def test_duplicate_ids_rejected(self):
        records = [{"call_id": "x", "transcript": "a"}, {"call_id": "x", "transcript": "b"}]
        with self.assertRaises(AuditError):
            audit_batch(records)

    def test_missing_id_rejected(self):
        with self.assertRaises(AuditError):
            audit_batch([{"transcript": "hello"}])

    def test_parallel_results_keep_input_order(self):
        records = [{"call_id": "a", "transcript": "safe"}, {"call_id": "b", "transcript": "safe"}]
        results = audit_batch(records, 2)
        self.assertEqual([result.call_id for result in results], ["a", "b"])

    def test_negated_statement_not_flagged(self):
        result = audit_one({"call_id": "5", "transcript": "I will not promise guaranteed returns."})
        self.assertEqual(result.status, "PASS")

if __name__ == "__main__":
    unittest.main()
