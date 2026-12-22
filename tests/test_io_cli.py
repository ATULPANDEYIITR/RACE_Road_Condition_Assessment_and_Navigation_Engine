import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from race.cli import main
from race.io import load_segments
from race.models import DataValidationError

SAMPLE = """segment_id,start_node,end_node,distance_km,roughness,potholes_per_km,crack_severity,drainage_severity,speed_limit_kph,one_way
R1,A,B,2,1,0,1,1,50,false
R2,B,C,2,2,1,1,1,50,false
"""


class CsvLoadingTests(unittest.TestCase):
    def _write_csv(self, content):
        temporary = tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="", delete=False)
        with temporary:
            temporary.write(content)
        self.addCleanup(Path(temporary.name).unlink, missing_ok=True)
        return temporary.name

    def test_loads_valid_csv(self):
        segments = load_segments(self._write_csv(SAMPLE))
        self.assertEqual(len(segments), 2)
        self.assertEqual(segments[0].segment_id, "R1")

    def test_rejects_missing_required_column(self):
        with self.assertRaisesRegex(DataValidationError, "missing required columns"):
            load_segments(self._write_csv("segment_id,start_node\nR1,A\n"))

    def test_reports_invalid_row_number(self):
        bad = SAMPLE.replace("R1,A,B,2,1,0,1,1,50,false", "R1,A,B,2,99,0,1,1,50,false")
        with self.assertRaisesRegex(DataValidationError, "row 2"):
            load_segments(self._write_csv(bad))

    def test_rejects_empty_dataset(self):
        with self.assertRaisesRegex(DataValidationError, "no road segments"):
            load_segments(self._write_csv(SAMPLE.splitlines()[0] + "\n"))

    def test_rejects_duplicate_header(self):
        duplicate_header = "segment_id,start_node,start_node,roughness,potholes_per_km,crack_severity,drainage_severity\n"
        with self.assertRaisesRegex(DataValidationError, "duplicate column"):
            load_segments(self._write_csv(duplicate_header))


class CliTests(unittest.TestCase):
    def _write_csv(self):
        temporary = tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="", delete=False)
        with temporary:
            temporary.write(SAMPLE)
        self.addCleanup(Path(temporary.name).unlink, missing_ok=True)
        return temporary.name

    def test_assess_json_output(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = main(["assess", "--input", self._write_csv(), "--format", "json"])
        self.assertEqual(result, 0)
        self.assertEqual(len(json.loads(output.getvalue())), 2)

    def test_route_text_output(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = main(["route", "--input", self._write_csv(), "--origin", "A", "--destination", "C"])
        self.assertEqual(result, 0)
        self.assertIn("A -> B -> C", output.getvalue())

    def test_bad_input_returns_error_code(self):
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            result = main(["assess", "--input", "/path/that/does/not/exist.csv"])
        self.assertEqual(result, 2)
        self.assertIn("error:", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
