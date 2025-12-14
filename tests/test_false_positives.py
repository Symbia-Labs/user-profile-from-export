import unittest
from pathlib import Path

from src.upfe import ingest
from src.upfe.features import compression_pressure

FIXTURES = Path(__file__).resolve().parent / "fixtures"


class FalsePositiveTest(unittest.TestCase):
    def test_long_term_not_triggering_compression(self):
        conv_dir = FIXTURES / "mixed_export"
        convos = ingest.load_conversations(conv_dir)
        messages = ingest.extract_messages(convos)
        result = compression_pressure.detect(messages)
        # "too long-term thinking" should not count as "too long"
        self.assertLess(result["ratio"], 0.2)


if __name__ == "__main__":
    unittest.main()
