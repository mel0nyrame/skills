"""Exercise real candidate workflows under native paths and a GBK default reader."""

from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/knowledge/recap/scripts'
sys.path.insert(0, str(SCRIPTS))
import documents as doc
import knowledge
import workflow
from storage import git, json_bytes


class PortabilityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve() / 'library with spaces'

    def test_status_candidate_and_migration_accept_native_git_paths(self):
        workflow.initialize(self.root)
        result = workflow.status(self.root)
        self.assertTrue(result['complete'])
        self.assertEqual(result['recovery_required'], [])
        state = workflow.begin(self.root, 'native', 'writer')
        self.assertEqual(workflow.worktree(self.root, state), self.root / '.worktree/native')
        self.assertEqual(workflow.migration_plan(self.root)['schema'], 'recap-migration/v2')

    def chinese_packet(self):
        source = doc.render({'schema': 'recap-source/v2', 'host': 'export', 'session_id': 'fixture',
            'acquired': '2026-11-08', 'locator': 'fixture:1', 'cutoff': 'message 1',
            'coverage': {'status': 'complete', 'scope': 'fixture', 'inspected': ['message 1'], 'gaps': []}},
            '# 来源\n\n已检查的中文来源与适用条件。\n')
        receipt = {'schema': 'recap-session-receipt/v1', 'host': 'export', 'session_id': 'fixture',
            'captured_at': '2026-11-08T00:00:00Z', 'status': 'complete',
            'source': {'locator': 'fixture:1', 'prefix_sha256': '0' * 64},
            'range': {'after': -1, 'through': 1},
            'represented_by': {'topics': ['topics/example.md'], 'sources': ['sources/export-fixture.md']}}
        changes = [
            {'path': 'sources/export-fixture.md', 'content': source},
            {'path': 'topics/example.md', 'document': {'title': '中文知识', 'type': 'concept',
                'acquired': '2026-11-08', 'sources': ['../sources/export-fixture.md'],
                'summary': '说明中文知识的适用条件',
                'body': '# 中文知识\n\n独立可读的中文解释与适用条件。\n\n[来源](../sources/export-fixture.md)\n'}},
            {'path': '.state/cursors/fixture.json', 'content': json.dumps(receipt)}]
        for change in changes:
            change.update(kind='add', expected_sha256=None, reason='Preserve inspected knowledge', evidence=['fixture:1'])
        packet = Path(self.temp.name) / 'packet.json'
        packet.write_bytes(json_bytes({'id': 'chinese', 'writer_id': 'writer', 'changes': changes}))
        return packet

    def test_chinese_candidate_cursor_and_publication_with_gbk_default(self):
        workflow.initialize(self.root)
        packet = self.chinese_packet()
        original = Path.read_text

        def gbk_read(path, encoding=None, errors=None, **kwargs):
            return original(path, encoding=encoding or 'gbk', errors=errors, **kwargs)

        with patch.object(Path, 'read_text', gbk_read):
            result = workflow.inspect(self.root, packet)
            self.assertEqual(result['status'], 'ready')
            workflow.publish(self.root, 'chinese', result['approval_sha256'])
        topic = (self.root / 'topics/example.md').read_text(encoding='utf-8')
        self.assertIn('独立可读的中文解释', topic)
        self.assertIn('已检查的中文来源', (self.root / 'sources/export-fixture.md').read_text(encoding='utf-8'))
        self.assertTrue((self.root / '.state/cursors/fixture.json').is_file())
        self.assertEqual(git(self.root, 'status', '--porcelain').stdout, b'')

    def test_cli_status_and_chinese_inspect_with_utf8_mode_disabled(self):
        workflow.initialize(self.root)
        packet = self.chinese_packet()
        environment = {**os.environ, 'PYTHONUTF8': '0', 'PYTHONIOENCODING': 'utf-8'}
        for arguments in (['status', '--all'], ['inspect', str(packet)]):
            with self.subTest(command=arguments[0]):
                result = subprocess.run([sys.executable, '-B', str(SCRIPTS / 'knowledge.py'),
                    '--root', str(self.root), *arguments], env=environment, capture_output=True, encoding='utf-8')
                self.assertEqual(result.returncode, 0, result.stderr)
                data = json.loads(result.stdout)
                if arguments[0] == 'status':
                    self.assertTrue(data['complete'])
                    self.assertEqual(data['recovery_required'], [])
                else:
                    self.assertEqual(data['status'], 'ready')

    def test_cli_packet_saved_as_utf8_bytes_can_be_inspected(self):
        workflow.initialize(self.root)
        changes = json.loads(self.chinese_packet().read_bytes())['changes']
        workflow.begin(self.root, 'chinese', 'writer')
        staging = Path(self.temp.name) / 'input'
        declarations = []
        for item in changes:
            target = staging / item['path']
            target.parent.mkdir(parents=True, exist_ok=True)
            content = (doc.build_topic(item['document'], '2026-11-08')
                       if 'document' in item else item['content'])
            target.write_text(content, encoding='utf-8')
            declarations.append({key: item[key] for key in ('path', 'kind', 'reason', 'evidence')})
        (staging / 'changes.json').write_bytes(json_bytes({'changes': declarations}))
        saved = Path(self.temp.name) / 'saved-packet.json'
        environment = {**os.environ, 'PYTHONUTF8': '0', 'PYTHONIOENCODING': 'utf-8'}
        with saved.open('wb') as output:
            result = subprocess.run([sys.executable, '-B', str(SCRIPTS / 'knowledge.py'),
                '--root', str(self.root), 'packet', 'chinese', '--from-dir', str(staging)],
                env=environment, stdout=output, stderr=subprocess.PIPE)
        self.assertEqual(result.returncode, 0, result.stderr.decode('utf-8'))
        self.assertIn('独立可读的中文解释', saved.read_text(encoding='utf-8'))
        self.assertEqual(json.loads(saved.read_bytes())['id'], 'chinese')
        self.assertEqual(workflow.inspect(self.root, saved)['status'], 'ready')

    def test_doctor_checks_portability_without_creating_an_absent_root(self):
        output = io.StringIO()
        with redirect_stdout(output):
            code = knowledge.main(['--root', str(self.root), 'doctor'])
        self.assertEqual(code, 0)
        result = json.loads(output.getvalue())
        self.assertTrue(result['portability']['ok'])
        self.assertEqual(result['portability']['errors'], [])
        self.assertFalse(result['creates_files'])
        self.assertFalse(self.root.exists())

    def test_doctor_reports_unsafe_workflow_without_creating_library(self):
        source = Path(self.temp.name) / 'workflow.py'
        for example in ("path.read_text()", "root == git_text('--show-toplevel')"):
            with self.subTest(example=example):
                source.write_text(example, encoding='utf-8')
                output = io.StringIO()
                with patch.object(workflow, '__file__', str(source)), redirect_stdout(output):
                    code = knowledge.main(['--root', str(self.root), 'doctor'])
                report = json.loads(output.getvalue())
                self.assertEqual(code, 2)
                self.assertFalse(report['portability']['ok'])
                self.assertTrue(report['portability']['errors'])
                self.assertFalse(report['creates_files'])
                self.assertFalse(self.root.exists())


if __name__ == '__main__':
    unittest.main()
