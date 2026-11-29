"""Exercise recap sync without credentials, GitHub writes or network access."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/knowledge/recap/scripts'
sys.path.insert(0, str(SCRIPTS))
import knowledge
import sync as github_sync
import workflow
from storage import KnowledgeError, digest, git, git_text, head, json_bytes, locked


TARGET = 'reader/recap-knowledge'
URL = f'https://github.com/{TARGET}.git'
BRANCH = 'refs/heads/recap-main'


class SyncTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name).resolve()
        self.root = self.base / 'library'
        self.bare = self.base / 'remote.git'
        git(self.base, 'init', '--bare', str(self.bare))
        workflow.initialize(self.root)
        self.visibility = 'private'
        self.full_name = None
        self.creation_fails = False
        self.pushes = []
        self.check_publication_lock = False
        fake_gh = patch.object(github_sync, 'gh', side_effect=self.fake_gh)
        self.gh = fake_gh.start()
        self.addCleanup(fake_gh.stop)
        transport = patch.object(github_sync, 'git', side_effect=self.local_transport)
        transport.start()
        self.addCleanup(transport.stop)

    def fake_gh(self, root, *args, error, as_json=False):
        self.assertEqual(root, self.root)
        if self.check_publication_lock:
            with locked(root, timeout=0):
                pass
            with self.assertRaisesRegex(KnowledgeError, 'Sync lock timed out'):
                with locked(root, timeout=0, sync=True):
                    self.fail('Overlapping sync should remain serialized')
        if args == ('api', '--hostname', 'github.com', 'user') and as_json:
            return {'login': 'reader'}
        if args[:3] == ('api', '--hostname', 'github.com') and as_json:
            target = args[3].removeprefix('repos/')
            return {'full_name': self.full_name or target, 'visibility': self.visibility,
                    'private': self.visibility != 'public'}
        self.assertEqual(args[:2], ('repo', 'create'))
        self.assertEqual(args[3:], ('--private',))
        if self.creation_fails:
            raise KnowledgeError(error)

    def local_transport(self, root, *args, **kwargs):
        if 'push' in args:
            self.assertIn('--no-force', args)
            self.assertIn('--no-follow-tags', args)
            self.assertIn('--recurse-submodules=no', args)
            self.assertIn('http.followRedirects=false', args)
            self.assertIn('protocol.allow=never', args)
            self.assertEqual(args[-3], '--')
            if self.check_publication_lock:
                with locked(root, timeout=0):
                    pass
            self.pushes.append(args[-1])
            url = git_text(root, 'remote', 'get-url', '--push', '--', args[-2])
            index = args.index('push')
            args = (*args[:index], '-c', 'protocol.file.allow=always',
                    '-c', 'protocol.https.allow=never', '-c', 'protocol.ssh.allow=never',
                    '-c', f'url.{self.bare.as_uri()}.insteadOf={url}', *args[index:])
        return git(root, *args, **kwargs)

    def cli(self, *args):
        stream = io.StringIO()
        with redirect_stdout(stream):
            code = knowledge.main(['--root', str(self.root), *args])
        return code, json.loads(stream.getvalue())

    def publish(self, operation):
        guide = (self.root / 'index.md').read_bytes()
        packet = self.base / f'{operation}.json'
        packet.write_bytes(json_bytes({'id': operation, 'writer_id': 'writer', 'changes': [{
            'path': 'index.md', 'kind': 'update', 'expected_sha256': digest(guide),
            'reason': 'Explain how to navigate this library', 'evidence': ['reviewed route'],
            'document': {'body': f'# Knowledge Library\n\nRead the {operation} routes.\n'},
        }]}))
        approval = workflow.inspect(self.root, packet)['approval_sha256']
        receipt = self.base / 'approval.json'
        receipt.write_bytes(json_bytes({'candidate_sha256': approval, 'evidence_locator': 'fixture approval'}))
        workflow.approve(self.root, operation, receipt)
        return workflow.publish(self.root, operation, approval)['commit']

    def test_verified_cleanup_creates_private_remote_and_pushes_full_formal_history_only(self):
        baseline = head(self.root)
        first = self.publish('first')
        self.gh.assert_not_called()
        git(self.root, 'branch', 'retained-candidate', baseline)
        git(self.root, 'tag', '-a', 'local-only-tag', '-m', 'local', baseline)
        git(self.root, 'config', 'push.followTags', 'true')
        drafts = self.root / 'drafts'
        (drafts / 'local.md').write_text('private draft', encoding='utf-8')
        code, result = self.cli('cleanup', 'first', '--sync')
        self.assertEqual(code, 0)
        self.assertEqual(result['status'], 'cleaned')
        self.assertEqual(result['sync'], {'status': 'synced', 'repository': TARGET, 'branch': BRANCH, 'commit': first})
        self.assertEqual(git_text(self.root, 'remote', 'get-url', 'origin'), URL)
        self.assertEqual(self.gh.call_args_list[1].args[1:], ('repo', 'create', TARGET, '--private'))
        self.assertEqual(git_text(self.bare, 'for-each-ref', '--format=%(refname)'), BRANCH)
        self.assertEqual(git_text(self.bare, 'rev-list', BRANCH).splitlines(), [first, baseline])
        self.assertEqual(head(self.root), first)
        self.assertTrue((drafts / 'local.md').exists())

    def test_creation_verification_and_push_do_not_hold_the_publication_lock(self):
        self.check_publication_lock = True
        commit = self.publish('first')
        code, result = self.cli('cleanup', 'first', '--sync')
        self.assertEqual(code, 0)
        self.assertEqual(result['sync'].get('commit'), commit, result['sync'])

    def test_cleanup_without_sync_flag_remains_local(self):
        self.publish('local')
        code, result = self.cli('cleanup', 'local')
        self.assertEqual(code, 0)
        self.assertNotIn('sync', result)
        self.gh.assert_not_called()

    def test_cleanup_sync_pins_verified_operation_even_if_branch_advanced(self):
        first = self.publish('first')
        second = self.publish('second')
        self.assertEqual(self.cli('cleanup', 'first', '--sync')[1]['sync']['commit'], first)
        self.assertEqual(git_text(self.bare, 'rev-parse', BRANCH), first)
        self.assertEqual(head(self.root), second)
        self.assertEqual(self.cli('cleanup', 'second', '--sync')[1]['sync']['commit'], second)
        self.assertEqual(git_text(self.bare, 'rev-parse', BRANCH), second)
        self.assertEqual(sum(call.args[1:3] == ('repo', 'create') for call in self.gh.call_args_list), 1)

    def test_sync_rejects_public_internal_and_redirected_repository(self):
        git(self.root, 'remote', 'add', 'origin', URL)
        for visibility, full_name in [('public', None), ('internal', None), ('private', 'other/renamed')]:
            with self.subTest(visibility=visibility, full_name=full_name):
                self.visibility, self.full_name = visibility, full_name
                code, result = self.cli('sync')
                self.assertEqual(code, 2)
                self.assertIn('not a verified private', result['error'])
        self.assertEqual(self.pushes, [])

    def test_sync_checks_effective_push_url_and_refuses_ambiguity(self):
        git(self.root, 'remote', 'add', 'origin', URL)
        git(self.root, 'config', 'remote.origin.pushurl', 'https://example.test/reader/library.git')
        self.assertEqual(self.cli('sync')[0], 2)
        self.gh.assert_not_called()
        git(self.root, 'config', 'remote.origin.pushurl', 'git@github.com:reader/selected.git')
        self.assertEqual(self.cli('sync')[1]['repository'], 'reader/selected')
        self.gh.reset_mock()
        git(self.root, 'config', '--add', 'remote.origin.pushurl', URL)
        self.assertEqual(self.cli('sync')[0], 2)
        self.gh.assert_not_called()
        git(self.root, 'remote', 'add', 'other', URL)
        self.assertIn('Multiple Git remotes', self.cli('sync')[1]['error'])
        self.gh.assert_not_called()

    def test_remote_changed_during_visibility_check_is_not_pushed(self):
        git(self.root, 'remote', 'add', 'origin', URL)

        def change_remote(root, *args, **kwargs):
            git(root, 'remote', 'set-url', 'origin', 'https://github.com/reader/other.git')
            return self.fake_gh(root, *args, **kwargs)

        self.gh.side_effect = change_remote
        code, result = self.cli('sync')
        self.assertEqual(code, 2)
        self.assertIn('configuration changed during verification', result['error'])
        self.assertEqual(self.pushes, [])

    def test_remote_without_a_push_url_returns_a_json_failure(self):
        git(self.root, 'config', 'remote.empty.fetch', '+refs/heads/*:refs/remotes/empty/*')
        code, result = self.cli('sync')
        self.assertEqual(code, 2)
        self.assertIn('supported github.com push URL', result['error'])
        self.gh.assert_not_called()
        self.assertEqual(self.pushes, [])

    def test_sync_checks_push_instead_of_rewrite_before_using_gh(self):
        git(self.root, 'remote', 'add', 'origin', URL)
        git(self.root, 'config', 'url.https://example.test/.pushInsteadOf', 'https://github.com/')
        self.assertIn('supported github.com push URL', self.cli('sync')[1]['error'])
        self.gh.assert_not_called()
        self.assertEqual(self.pushes, [])

    def test_unpublished_candidate_cannot_trigger_sync(self):
        workflow.begin(self.root, 'pending', 'writer')
        stream = io.StringIO()
        with redirect_stderr(stream):
            code = knowledge.main(['--root', str(self.root), 'cleanup', 'pending', '--sync'])
        self.assertEqual(code, 2)
        self.assertIn('successfully published', stream.getvalue())
        self.gh.assert_not_called()
        self.assertEqual(self.pushes, [])

    def test_sync_failure_reports_saved_cleanup_and_standalone_retry_keeps_same_commit(self):
        commit = self.publish('first')
        git(self.root, 'config', '--local', 'recap.github-repository', 'alternate')
        self.creation_fails = True
        code, result = self.cli('cleanup', 'first', '--sync')
        self.assertEqual(code, 0)
        self.assertEqual(result['status'], 'cleaned')
        self.assertEqual(result['sync']['status'], 'failed')
        self.assertEqual(git_text(self.root, 'remote'), '')
        self.assertEqual(self.pushes, [])
        self.creation_fails = False
        code, result = self.cli('sync')
        self.assertEqual(code, 0)
        self.assertEqual(result['repository'], 'reader/alternate')
        self.assertEqual(result['commit'], commit)
        self.assertEqual(git_text(self.bare, 'rev-parse', BRANCH), commit)
        self.assertEqual(head(self.root), commit)

    def test_older_publication_rejection_directs_user_to_sync_current_branch(self):
        git(self.root, 'remote', 'add', 'origin', URL)
        first = self.publish('first')
        second = self.publish('second')
        self.assertEqual(self.cli('cleanup', 'second', '--sync')[1]['sync']['commit'], second)
        code, result = self.cli('cleanup', 'first', '--sync')
        self.assertEqual(code, 0)
        self.assertIn('Run sync to try the current formal branch', result['sync']['error'])
        self.assertEqual(self.pushes, [f'{second}:{BRANCH}', f'{first}:{BRANCH}'])
        self.assertEqual(self.cli('sync')[1]['commit'], second)

    def test_divergent_remote_rejects_non_fast_forward_and_next_save_retries(self):
        git(self.root, 'remote', 'add', 'origin', URL)
        other = self.base / 'other'
        workflow.initialize(other)
        git(other, 'commit', '--allow-empty', '-m', 'Remote-only work')
        upstream = head(other)
        git(other, 'push', str(self.bare), f'HEAD:{BRANCH}')
        first = self.publish('first')
        code, result = self.cli('cleanup', 'first', '--sync')
        self.assertEqual(code, 0)
        self.assertIn('Remote branch has commits', result['sync']['error'])
        self.assertEqual(git_text(self.bare, 'rev-parse', BRANCH), upstream)
        self.assertEqual(head(self.root), first)
        second = self.publish('second')
        self.cli('cleanup', 'second', '--sync')
        self.assertEqual(self.pushes, [f'{first}:{BRANCH}', f'{second}:{BRANCH}'])
        self.assertEqual(git_text(self.bare, 'rev-parse', BRANCH), upstream)
        self.assertEqual(head(self.root), second)
