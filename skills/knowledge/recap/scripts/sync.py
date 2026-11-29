"""Push a formal recap commit to one verified private GitHub repository."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess

from storage import KnowledgeError, assert_clean, assert_no_pending, git, git_text, head, locked
from workflow import get_state, managed


OWNER = r'[A-Za-z0-9][A-Za-z0-9-]{0,38}'
NAME = r'[A-Za-z0-9_.-]{1,100}'
GITHUB_URL = re.compile(rf'(?:https://github\.com/|ssh://git@github\.com/|git@github\.com:)({OWNER})/({NAME}?)(?:\.git)?')


class NonFastForward(KnowledgeError):
    pass


def gh(root, *arguments, error, as_json=False):
    executable = shutil.which('gh')
    if not executable:
        raise KnowledgeError('GitHub CLI (gh) is unavailable; install and authenticate it separately')
    env = dict(os.environ, GH_HOST='github.com', GH_PROMPT_DISABLED='1', GH_NO_UPDATE_NOTIFIER='1')
    result = subprocess.run([executable, *arguments], cwd=root, env=env,
                            input=b'', capture_output=True, timeout=30)
    if result.returncode:
        raise KnowledgeError(error)
    if as_json:
        try:
            data = json.loads(result.stdout)
        except ValueError:
            data = None
        if not isinstance(data, dict):
            raise KnowledgeError('GitHub CLI returned invalid repository or account data')
        return data


def create_remote(root):
    setting = git(root, 'config', '--local', '--get-all', 'recap.github-repository', check=False)
    names = setting.stdout.decode().splitlines() if setting.returncode == 0 else []
    if setting.returncode not in (0, 1) or len(names) > 1:
        raise KnowledgeError('Set at most one local recap.github-repository value')
    name = names[0] if names else 'recap-knowledge'
    if not re.fullmatch(NAME, name) or name in ('.', '..') or name.lower().endswith('.git'):
        raise KnowledgeError('recap.github-repository must be a GitHub repository name without an owner or .git suffix')
    account = gh(root, 'api', '--hostname', 'github.com', 'user', as_json=True,
                 error='Cannot identify the authenticated GitHub account; check gh auth status').get('login')
    if not isinstance(account, str) or not re.fullmatch(OWNER, account):
        raise KnowledgeError('GitHub CLI returned an invalid account login')
    target = f'{account}/{name}'
    gh(root, 'repo', 'create', target, '--private',
       error='Private repository creation failed; check gh authentication, network access, and name availability')
    if git_text(root, 'remote'):
        raise KnowledgeError('A remote was configured during repository creation; review it before retrying')
    git(root, 'remote', 'add', 'origin', f'https://github.com/{target}.git')
    return 'origin'


def push_url(root, remote):
    urls = git_text(root, 'remote', 'get-url', '--push', '--all', '--', remote).splitlines()
    if len(urls) != 1:
        raise KnowledgeError('Configure exactly one supported github.com push URL for the remote')
    return urls[0]


def push_target(root, url):
    match = GITHUB_URL.fullmatch(url)
    if not match:
        raise KnowledgeError('Configure exactly one supported github.com push URL for the remote')
    owner, name = match.groups()
    if name in ('.', '..') or name.lower().endswith('.git'):
        raise KnowledgeError('The GitHub push URL does not name a repository')
    target = f'{owner}/{name}'
    data = gh(root, 'api', '--hostname', 'github.com', f'repos/{target}', as_json=True,
              error='Cannot verify the GitHub push repository; check gh access and the remote URL')
    full_name = data.get('full_name')
    if (data.get('visibility') != 'private' or data.get('private') is not True
            or not isinstance(full_name, str) or full_name.lower() != target.lower()):
        raise KnowledgeError('The configured push repository is not a verified private GitHub repository')
    return full_name


def push(root, remote, commit, branch):
    # The publisher isolates global Git config. Supply noninteractive gh HTTPS credentials here.
    result = git(root, '-c', f'remote.{remote}.mirror=false', '-c', 'http.followRedirects=false',
                 '-c', 'protocol.allow=never', '-c', 'protocol.https.allow=always', '-c', 'protocol.ssh.allow=always',
                 '-c', 'core.sshCommand=ssh -o BatchMode=yes',
                 '-c', 'credential.helper=', '-c', 'credential.https://github.com.helper=!gh auth git-credential',
                 'push', '--porcelain', '--no-force', '--no-follow-tags', '--recurse-submodules=no',
                 '--', remote, f'{commit}:{branch}', input=b'', check=False, timeout=120)
    if result.returncode:
        if b'(non-fast-forward)' in result.stdout or b'(fetch first)' in result.stdout:
            raise NonFastForward('Remote branch has commits not in this revision; reconcile explicitly before retrying')
        raise KnowledgeError('Git push failed; check network access, Git credentials, and remote branch rules')


def publication_snapshot(root, operation):
    with locked(root):
        branch = managed(root)['branch']
        assert_no_pending(root)
        assert_clean(root)
        commit = head(root)
        if operation is not None:
            state = get_state(root, operation)
            if state['status'] != 'cleaned':
                raise KnowledgeError('Finish verified publication cleanup before synchronizing this operation')
            published = state['published_commit']
            if (not re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}', published)
                    or git(root, 'merge-base', '--is-ancestor', published, commit, check=False).returncode):
                raise KnowledgeError('The verified publication is not in the current formal branch history')
            commit = published
        if git_text(root, 'rev-parse', '--is-shallow-repository') != 'false':
            raise KnowledgeError('Use a complete local Git history before synchronizing')
        return branch, commit


def synchronize(root, operation=None):
    """Push the verified operation's commit, or the current branch on an explicit retry."""
    with locked(root, sync=True):
        branch, commit = publication_snapshot(root, operation)
        remotes = git_text(root, 'remote').splitlines()
        if len(remotes) > 1:
            raise KnowledgeError('Multiple Git remotes are configured; leave one GitHub sync destination')
        remote = remotes[0] if remotes else create_remote(root)
        url = push_url(root, remote)
        target = push_target(root, url)
        if git_text(root, 'remote').splitlines() != [remote] or push_url(root, remote) != url:
            raise KnowledgeError('Git remote configuration changed during verification; retry sync')
        try:
            push(root, remote, commit, branch)
        except NonFastForward as exc:
            if operation is not None and commit != head(root):
                raise KnowledgeError('The published revision is older than local HEAD. '
                                     'Run sync to try the current formal branch before reconciling.') from exc
            raise
        return {'status': 'synced', 'repository': target, 'branch': branch, 'commit': commit}


def sync_result(root, operation=None):
    try:
        return synchronize(root, operation)
    except subprocess.TimeoutExpired:
        return {'status': 'failed', 'error': 'GitHub sync timed out; retry to reconcile the remote state'}
    except KnowledgeError as exc:
        return {'status': 'failed', 'error': str(exc)}
    except (OSError, ValueError, KeyError, TypeError):
        return {'status': 'failed', 'error': 'Cannot read or update the local Git sync state'}
