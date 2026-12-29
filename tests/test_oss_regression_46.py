import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from envdoctor import main


class KeyCaseTests(unittest.TestCase):
    def test_case_mismatch_is_distinct_from_missing(self):
        with tempfile.TemporaryDirectory() as folder:
            example = Path(folder) / ".env.example"
            env = Path(folder) / ".env"
            example.write_text("PORT=\nTOKEN=\nDEBUG=\n")
            env.write_text("Port=private123\nDEBUG=true\ndebug=false\n")
            argv = ["envdoctor", "check", "--example", str(example), "--env", str(env), "--json"]
            stdout, stderr = io.StringIO(), io.StringIO()
            with patch("sys.argv", argv), redirect_stdout(stdout), redirect_stderr(stderr):
                code = main()

        self.assertEqual(code, 1)
        self.assertEqual(stderr.getvalue(), "")
        assert json.loads(stdout.getvalue()) == {
            "PORT": "key case mismatch",
            "TOKEN": "missing",
            "DEBUG": "OK",
        }
