"""Tests for the COVID-19 vaccination log generator."""

import os
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

import LogGenerator  # noqa: E402


class LogGeneratorTest(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.source = os.path.join(self.tmpdir.name, "source.csv")
        with open(self.source, "w", encoding="utf-8", newline="") as handle:
            handle.write("country,doses\n")
            handle.write("Brazil,1\n")
            handle.write("Portugal,2\n")
            handle.write("Japan,3\n")
        self.placeholder = os.path.join(self.tmpdir.name, "LastLine.txt")
        self.log_dir = os.path.join(self.tmpdir.name, "logs")

    def test_get_line_count_includes_header(self):
        self.assertEqual(LogGenerator.get_line_count(self.source), 3)

    def test_make_log_skips_header_and_resumes(self):
        dest = os.path.join(self.tmpdir.name, "batch.log")
        written = LogGenerator.make_log(0, 2, self.source, dest)
        self.assertEqual(written, 2)
        with open(dest, encoding="utf-8") as handle:
            rows = [line.strip() for line in handle]
        self.assertEqual(rows, ["Brazil,1", "Portugal,2"])

        dest_2 = os.path.join(self.tmpdir.name, "batch2.log")
        written = LogGenerator.make_log(2, 2, self.source, dest_2)
        self.assertEqual(written, 1)
        with open(dest_2, encoding="utf-8") as handle:
            rows = [line.strip() for line in handle]
        self.assertEqual(rows, ["Japan,3"])

    def test_generate_logs_writes_placeholder_and_wraps(self):
        written = LogGenerator.generate_logs(
            5,
            source_data=self.source,
            log_dir=self.log_dir,
            placeholder=self.placeholder,
        )
        self.assertEqual(written, 5)
        with open(self.placeholder, encoding="utf-8") as handle:
            self.assertEqual(handle.read().strip(), "2")
        self.assertTrue(os.listdir(self.log_dir))


if __name__ == "__main__":
    unittest.main()
