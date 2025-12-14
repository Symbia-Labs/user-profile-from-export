import unittest
from pathlib import Path

from src.upfe import ingest
from src.upfe.features import compression_pressure

FIXTURES = Path(__file__).resolve().parent / "fixtures"


class CompressionTest(unittest.TestCase):
    def test_typos_detected(self):
        conv_dir = FIXTURES / "typo_export"
        convos = ingest.load_conversations(conv_dir)
        messages = ingest.extract_messages(convos)
        result = compression_pressure.detect(messages)
        self.assertGreaterEqual(result["signals_seen"], 2)
        self.assertEqual(result["decision"], "high_compression_pressure")

    def test_false_positive_long_term_ignored(self):
        conv_dir = FIXTURES / "mixed_export"
        convos = ingest.load_conversations(conv_dir)
        messages = ingest.extract_messages(convos)
        result = compression_pressure.detect(messages)
        self.assertLessEqual(result["signals_seen"], 2)


if __name__ == "__main__":
    unittest.main()
