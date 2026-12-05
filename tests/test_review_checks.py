"""Exercise documentation and PR checks with valid and invalid inputs."""

from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from scripts import check_docs


VALID_PR = '''## Summary

```diff
- temporary check
+ repository check
```

## Evidence

- **Before:** Broken links reached review.
  **After:** The checker rejects a missing target and passes a valid link.

## Merge Danger

**Door:** two-way

**Blast Radius:** checks
'''


class DocumentationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        subprocess.run(['git', 'init'], cwd=self.root, check=True, capture_output=True)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
        return path

    def test_encoded_paths_anchors_and_reference_links(self):
        self.write('中文 file.md', '# `Some` API\n\n# 重复\n\n# 重复\n')
        path = self.write('source.md', '[code](%E4%B8%AD%E6%96%87%20file.md#some-api)\n'
                          '[duplicate][ref]\n[ref]: <中文 file.md#重复-1> "Title"\n')
        self.assertEqual(check_docs.check_document(path), [])
        path.write_text('[bad](中文%20file.md#missing)\n[undefined][absent]\n', encoding='utf-8')
        errors = check_docs.check_document(path)
        self.assertTrue(any('missing anchor' in error for error in errors))
        self.assertTrue(any('undefined reference' in error for error in errors))

    def test_shared_target_is_parsed_once_per_scan(self):
        self.write('target.md', '# API\n')
        for name in ('a.md', 'b.md'):
            self.write(name, '[API](target.md#api)\n')
        with patch.object(check_docs, 'anchors', wraps=check_docs.anchors) as parse:
            self.assertEqual(check_docs.check(self.root)[1], [])
            parse.assert_called_once_with('# API\n')
        self.write('target.md', '# Renamed\n')
        self.assertEqual(check_docs.check(self.root)[1], [
            f'{self.root / name}: missing anchor target.md#api' for name in ('a.md', 'b.md')
        ])

    def test_repository_scan_pairs_and_fixture_exclusion(self):
        self.write('README.md', '[中文](README.zh.md)\n')
        self.write('README.zh.md', '[English](README.md)\n')
        self.write('docs/guide.md', '[中文](guide.zh.md)\n')
        self.write('docs/guide.zh.md', '[English](guide.md)\n')
        self.write('tests/fixtures/invalid.md', '[deliberate](absent.md)\n')
        self.assertEqual(check_docs.check(self.root)[1], [])
        (self.root / 'docs/guide.zh.md').unlink()
        self.assertTrue(any('missing bilingual pair' in error
                            for error in check_docs.check(self.root)[1]))

class PullRequestTests(unittest.TestCase):
    def test_event_cli_reads_body_as_data_and_rejects_missing_pull_request(self):
        with tempfile.TemporaryDirectory() as directory:
            event = Path(directory) / 'event.json'
            event.write_text(json.dumps({'pull_request': {'body': VALID_PR}}), encoding='utf-8')
            command = [sys.executable, '-B', '-m', 'scripts.check_pr_body', '--event', str(event)]
            root = Path(__file__).resolve().parents[1]
            result = subprocess.run(command, cwd=root, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            event.write_text('{}', encoding='utf-8')
            self.assertNotEqual(subprocess.run(command, cwd=root, capture_output=True).returncode, 0)
if __name__ == '__main__':
    unittest.main()
