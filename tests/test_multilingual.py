import unittest
from pathlib import Path

from src.upfe import ingest
from src.upfe.features import compression_pressure

FIXTURES = Path(__file__).resolve().parent / "fixtures"


class MultilingualTest(unittest.TestCase):
    def test_spanish_compression_detected(self):
        conv_dir = FIXTURES / "spanish_export"
        convos = ingest.load_conversations(conv_dir)
        messages = ingest.extract_messages(convos)
        result = compression_pressure.detect(messages)
        self.assertGreaterEqual(result["signals_seen"], 2)
        self.assertEqual(result["decision"], "high_compression_pressure")


if __name__ == "__main__":
    unittest.main()
