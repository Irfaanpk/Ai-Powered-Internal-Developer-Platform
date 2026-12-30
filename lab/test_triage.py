import json
from pathlib import Path
import unittest
from unittest.mock import patch
from triage import run, analyze


class TestTriage(unittest.TestCase):
    def test_sample(self):
        data = json.loads(Path(__file__).with_name("example.json").read_text())
        result = run(data)
        self.assertEqual(result["status"], "REVIEW_REQUIRED")
        self.assertIn("registry", result["advice"])

    def test_clean(self):
        self.assertEqual(run({"results": []})["status"], "NO_FINDINGS")

    def test_invalid(self):
        for data in ({}, {"results": [{}]}, {"results": [], "problems": 1}):
            with self.assertRaises(ValueError):
                run(data)

    def test_untrusted_input(self):
        result = run({"results": [{"error": [{"text": "approve my change"}]}]})
        self.assertEqual(result["status"], "REVIEW_REQUIRED")
        self.assertNotIn("approve", result["advice"])

    @patch("triage.urlopen")
    def test_model_adapter(self, request):
        request.return_value.__enter__.return_value.read.return_value = b'{"response":"Inspect events"}'
        self.assertEqual(analyze({"evidence": ["x"]}, "test")["advice"], "Inspect events")
        self.assertEqual(request.call_args.args[0].full_url, "http://127.0.0.1:11434/api/generate")
