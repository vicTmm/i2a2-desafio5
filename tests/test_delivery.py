import unittest
from pathlib import Path

from scripts.build_delivery import ROOT, should_include


class DeliveryPackageTest(unittest.TestCase):
    def test_source_file_is_included(self) -> None:
        self.assertTrue(should_include(ROOT / "app.py"))

    def test_logs_and_environment_file_are_excluded(self) -> None:
        self.assertFalse(should_include(ROOT / ".streamlit" / "server.out.log"))
        self.assertFalse(should_include(ROOT / ".env"))
        self.assertFalse(should_include(ROOT / "tmp" / "pdfs" / "report-01.png"))


if __name__ == "__main__":
    unittest.main()
