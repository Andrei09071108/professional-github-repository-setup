import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class SummaryTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, ROOT / "src/summary.py", *args],
                              capture_output=True, text=True)

    def assert_error(self, result, message):
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn(message, result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_original_example(self):
        result = self.run_cli(ROOT / "examples/tickets.csv")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), "Open items: 2")

    def test_header_only(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "queue.csv"
            path.write_text("id,status\n", encoding="utf-8")
            result = self.run_cli(path)
            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stdout.strip(), "Open items: 0")

    def test_missing_argument(self):
        self.assert_error(self.run_cli(), "path")

    def test_unreadable_paths(self):
        with tempfile.TemporaryDirectory() as folder:
            for path in (Path(folder), Path(folder) / "missing.csv"):
                with self.subTest(path=path):
                    self.assert_error(self.run_cli(path), "Cannot read")

    def test_invalid_csv(self):
        cases = [
            (b"", "empty"),
            (b"id,name\n", "'status' column"),
            (b"status,status\n", "'status' column"),
            (b"id,status\n1\n", "number of fields"),
            (b"id,status\n1,open,extra\n", "number of fields"),
            (b'status\n"unfinished', "Invalid CSV format"),
            (b"status\n\xff", "UTF-8"),
        ]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "queue.csv"
            for data, message in cases:
                with self.subTest(data=data):
                    path.write_bytes(data)
                    self.assert_error(self.run_cli(path), message)

    def test_valid_csv_variants(self):
        cases = [
            ("UTF-8 BOM", "\ufeffstatus\nopen\n", 1),
            ("Unicode", "name,status\nZo\u00eb,open\n\u6771,closed\n", 1),
            ("quoted comma", 'name,status\n"one, two",open\n', 1),
            ("quoted newline", 'name,status\n"one\ntwo",open\n', 1),
            ("status first", "status,id\nopen,1\nclosed,2\n", 1),
            ("status in middle", "id,status,name\n1,open,A\n2,closed,B\n", 1),
            ("exact match", "status\nopen\nOPEN\n open\nopen \n", 1),
            ("CRLF", "id,status\r\n1,open\r\n2,open\r\n", 2),
            ("all closed", "status\nclosed\nclosed\n", 0),
        ]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "queue.csv"
            for label, content, expected in cases:
                with self.subTest(scenario=label):
                    path.write_bytes(content.encode("utf-8"))
                    result = self.run_cli(path)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout, f"Open items: {expected}\n")
                    self.assertEqual(result.stderr, "")
