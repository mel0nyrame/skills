"""Check shared validation environment, command ordering, and failure handling."""

import contextlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from scripts import check_repository


class RepositoryCheckTests(unittest.TestCase):
    def test_failure_stops_later_checks_and_preserves_exit_code(self):
        for failed_index in range(len(check_repository.CHECKS)):
            with self.subTest(failed_index=failed_index):
                results = [subprocess.CompletedProcess([], 0)] * failed_index
                results.append(subprocess.CompletedProcess([], 7))
                with patch.object(check_repository.subprocess, 'run', side_effect=results) as run:
                    with contextlib.redirect_stdout(io.StringIO()):
                        self.assertEqual(check_repository.main([]), 7)
                    self.assertEqual(run.call_count, failed_index + 1)

    def test_cli_filters_real_discovery_without_losing_encoding_environment(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / 'tests').mkdir()
            (root / 'tests/test_selected.py').write_text(
                'import os, sys, unittest\n'
                'class Selected(unittest.TestCase):\n'
                '    def test_first(self):\n'
                '        self.assertEqual(sys.flags.utf8_mode, 0)\n'
                '        self.assertEqual(sys.stdout.encoding.lower(), "utf-8")\n'
                '        print("中文输出")\n'
                '    def test_second(self):\n'
                '        self.assertEqual(os.environ["PYTHONUTF8"], "0")\n'
                '    def test_excluded(self):\n'
                '        self.fail("name filter failed")\n', encoding='utf-8')
            (root / 'tests/test_excluded.py').write_text(
                'raise AssertionError("file filter failed")\n', encoding='utf-8')
            code = ('from pathlib import Path; from scripts import check_repository as runner; '
                    f'runner.ROOT = Path({str(root)!r}); '
                    'runner.CHECKS = runner.CHECKS[:1]; '
                    'raise SystemExit(runner.main())')
            env = {**os.environ, 'PYTHONUTF8': '1', 'PYTHONIOENCODING': 'utf-8',
                   'PYTHONPATH': str(check_repository.ROOT)}
            result = subprocess.run([sys.executable, '-B', '-c', code,
                '--test-pattern', 'test_selected.py', '--test-name', 'first', '--test-name', 'second'],
                cwd=temporary, env=env, capture_output=True, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('Ran 2 tests', result.stderr)
        self.assertIn('中文输出', result.stdout)

if __name__ == '__main__':
    unittest.main()
