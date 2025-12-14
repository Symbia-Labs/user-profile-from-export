import unittest
from pathlib import Path

from src.upfe import ingest
from src.upfe.features import pushback_tolerance

FIXTURES = Path(__file__).resolve().parent / "fixtures"


class PushbackTest(unittest.TestCase):
    def test_pushback_requests_detected(self):
        conv = {
            "id": "pb-1",
            "title": "Challenge me",
            "create_time": 1700000400,
            "mapping": {
                "u1": {
                    "id": "u1",
                    "message": {
                        "id": "u1",
                        "author": {"role": "user"},
                        "create_time": 1700000401,
                        "content": {"content_type": "text", "parts": ["push back hard and ask questions if unclear"]},
                    },
                },
                "u2": {
                    "id": "u2",
                    "message": {
                        "id": "u2",
                        "author": {"role": "user"},
                        "create_time": 1700000402,
                        "content": {"content_type": "text", "parts": ["poke holes, be candid and correct me"]},
                    },
                },
            },
            "current_node": "u2",
        }

        messages = ingest.extract_messages([conv])
        result = pushback_tolerance.detect(messages)

        self.assertGreaterEqual(result["signals_seen"], 2)
        self.assertIn(result["decision"], ["medium_pushback_tolerance", "high_pushback_tolerance"])


if __name__ == "__main__":
    unittest.main()
