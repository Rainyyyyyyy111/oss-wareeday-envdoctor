import io
import tempfile
import unittest
from contextlib import chdir, redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import envdoctor


class ExtraKeyTests(unittest.TestCase):
    def test_extra_entries_and_help(self):
        with tempfile.TemporaryDirectory() as folder, chdir(folder):
            Path(".env.example").write_text("PORT=\n")
            for extra, expected in [
                ("EXTRA=dummy_one\nEXTRA=dummy_two", 0),
                ("BAD-KEY=dummy_one", 2),
                ("EXTRA='dummy_one", 2),
            ]:
                with self.subTest(extra=extra):
                    Path(".env").write_text(f"PORT=8080\n{extra}\n")
                    out, err = io.StringIO(), io.StringIO()
                    with (
                        patch("sys.argv", ["envdoctor", "check", "--json"]),
                        redirect_stdout(out),
                        redirect_stderr(err),
                    ):
                        code = envdoctor.main()
                    self.assertEqual(code, expected)
                    self.assertEqual(out.getvalue(), '{"PORT": "OK"}\n' if expected == 0 else "")
                    self.assertEqual(
                        err.getvalue(),
                        "" if expected == 0 else "environment file: Invalid entry in .env on line 2\n",
                    )

        help_text = io.StringIO()
        with (
            patch("sys.argv", ["envdoctor", "check", "--help"]),
            redirect_stdout(help_text),
            self.assertRaises(SystemExit) as exit_info,
        ):
            envdoctor.main()
        self.assertEqual(exit_info.exception.code, 0)
        assert "Every entry must parse" in " ".join(help_text.getvalue().split())
