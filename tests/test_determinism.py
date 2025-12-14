import json
import tempfile
import unittest
from pathlib import Path

from src.upfe import synthesize

FIXTURES = Path(__file__).resolve().parent / "fixtures"


class DeterminismTest(unittest.TestCase):
    def test_outputs_are_identical(self):
        conv_dir = FIXTURES / "minimal_export"
        with tempfile.TemporaryDirectory() as out1, tempfile.TemporaryDirectory() as out2:
            synthesize.run_pipeline(conv_dir, None, Path(out1))
            synthesize.run_pipeline(conv_dir, None, Path(out2))

            data1 = Path(out1, "user.json").read_bytes()
            data2 = Path(out2, "user.json").read_bytes()
            self.assertEqual(data1, data2)

            report1 = Path(out1, "profile_report.md").read_bytes()
            report2 = Path(out2, "profile_report.md").read_bytes()
            self.assertEqual(report1, report2)


if __name__ == "__main__":
    unittest.main()
