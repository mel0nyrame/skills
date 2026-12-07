"""Check skill, plugin-manifest, and decision-filename structure."""

import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
SKILL_NAME = re.compile(r'^[a-z0-9][a-z0-9-]*$')
SEMVER = re.compile(r'^\d+\.\d+\.\d+$')
ADR_NAMES = (
    re.compile(r'^\d{4}--[a-z0-9]+(?:-[a-z0-9]+)*\.md$'),
    re.compile(r'^\d{4}-\d{2}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*\.md$'),
)


def scalar(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in '"\'':
        return value[1:-1]
    return value


def frontmatter(path):
    lines = path.read_text(encoding='utf-8').splitlines()
    if not lines or lines[0].strip() != '---':
        raise ValueError('missing frontmatter')
    try:
        end = lines.index('---', 1)
    except ValueError:
        raise ValueError('unterminated frontmatter') from None
    fields = {}
    for line in lines[1:end]:
        if not line.strip() or line.startswith((' ', '\t', '#')):
            continue
        key, separator, value = line.partition(':')
        if separator:
            fields[key.strip()] = scalar(value)
    return fields


def nested_yaml(path):
    data = {}
    section = None
    for raw in path.read_text(encoding='utf-8').splitlines():
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        indent = len(line) - len(line.lstrip())
        key, separator, value = line.strip().partition(':')
        if not separator:
            continue
        if indent == 0:
            if value.strip():
                data[key] = scalar(value)
                section = None
            else:
                section = data.setdefault(key, {})
        elif indent == 2 and section is not None:
            section[key] = scalar(value)
    return data


def load_json(path, errors, label):
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError) as error:
        errors.append(f'{label}: unreadable JSON ({error})')
        return None


def check_skill(path, errors):
    skill = path.parent
    label = str(skill.relative_to(ROOT))
    try:
        fields = frontmatter(path)
    except ValueError as error:
        errors.append(f'{label}/SKILL.md: {error}')
        return
    name = fields.get('name', '')
    if not name:
        errors.append(f'{label}/SKILL.md: missing name')
    elif name != skill.name:
        errors.append(f'{label}/SKILL.md: name {name!r} does not match directory')
    elif not SKILL_NAME.match(name):
        errors.append(f'{label}/SKILL.md: invalid name {name!r}')
    description = fields.get('description', '')
    if not description:
        errors.append(f'{label}/SKILL.md: missing description')
    elif len(description) > 1024:
        errors.append(f'{label}/SKILL.md: description exceeds 1024 characters')

    metadata = skill / 'agents' / 'openai.yaml'
    if not metadata.is_file():
        errors.append(f'{label}: missing agents/openai.yaml')
        return
    interface = nested_yaml(metadata)
    for key in ('display_name', 'short_description'):
        if not interface.get('interface', {}).get(key):
            errors.append(f'{label}/agents/openai.yaml: missing interface.{key}')
    policy = interface.get('policy', {})
    invocation = policy.get('allow_implicit_invocation')
    if 'allow_implicit_invocation' in policy and invocation not in ('true', 'false'):
        errors.append(f'{label}/agents/openai.yaml: policy.allow_implicit_invocation must be true or false')
    if fields.get('disable-model-invocation') == 'true' and invocation != 'false':
        errors.append(f'{label}/agents/openai.yaml: explicit-only skill must set allow_implicit_invocation: false')


def source_path(entry):
    source = entry.get('source')
    if isinstance(source, dict):
        source = source.get('path')
    return str(source or '')


def check_manifests(errors):
    claude_path = ROOT / '.claude-plugin' / 'plugin.json'
    codex_path = ROOT / '.codex-plugin' / 'plugin.json'
    claude = load_json(claude_path, errors, '.claude-plugin/plugin.json')
    codex = load_json(codex_path, errors, '.codex-plugin/plugin.json')
    markets = [
        ('.claude-plugin/marketplace.json',
         load_json(ROOT / '.claude-plugin' / 'marketplace.json', errors,
                   '.claude-plugin/marketplace.json')),
        ('.agents/plugins/marketplace.json',
         load_json(ROOT / '.agents' / 'plugins' / 'marketplace.json', errors,
                   '.agents/plugins/marketplace.json')),
    ]
    if not (claude and codex and all(data for _, data in markets)):
        return

    for label, data in (('.claude-plugin/plugin.json', claude),
                        ('.codex-plugin/plugin.json', codex)):
        for key in ('name', 'version', 'description', 'license'):
            if not data.get(key):
                errors.append(f'{label}: missing {key}')
        if data.get('version') and not SEMVER.match(str(data['version'])):
            errors.append(f'{label}: version is not semver')
        if not data.get('author', {}).get('name'):
            errors.append(f'{label}: missing author.name')

    if claude.get('name') != codex.get('name'):
        errors.append('plugin manifests: names differ')
    if claude.get('version') != codex.get('version'):
        errors.append('plugin manifests: versions differ')

    roots = claude.get('skills', [])
    if not isinstance(roots, list) or not roots:
        errors.append('.claude-plugin/plugin.json: skills must be a nonempty list')
        roots = []
    root_paths = []
    for entry in roots:
        path = (ROOT / entry).resolve()
        if not path.is_dir():
            errors.append(f'.claude-plugin/plugin.json: missing skill root {entry}')
        else:
            root_paths.append(path)
    codex_root = (ROOT / str(codex.get('skills', ''))).resolve()
    if not codex_root.is_dir():
        errors.append(f'.codex-plugin/plugin.json: missing skill root {codex.get("skills")}')

    for category in sorted((ROOT / 'skills').iterdir()):
        if category.is_dir() and not any(category.resolve().is_relative_to(base) for base in root_paths):
            errors.append(f'skills/{category.name}: category is not a plugin.json skill root')

    for skill in sorted((ROOT / 'skills').glob('*/*/SKILL.md')):
        directory = skill.parent.resolve()
        if not any(directory.is_relative_to(base) for base in root_paths):
            errors.append(f'{directory.relative_to(ROOT)}: not covered by plugin.json skills')
        if not directory.is_relative_to(codex_root):
            errors.append(f'{directory.relative_to(ROOT)}: not covered by the Codex skill root')

    market_names = [data.get('name') for _, data in markets]
    if len(set(market_names)) != 1 or not market_names[0]:
        errors.append('marketplaces: names differ or are empty')
    for label, market in markets:
        plugins = market.get('plugins', [])
        if not isinstance(plugins, list) or not plugins:
            errors.append(f'{label}: plugins must be a nonempty list')
            continue
        names = [entry.get('name') for entry in plugins if isinstance(entry, dict)]
        if claude.get('name') not in names:
            errors.append(f'{label}: plugin name is not listed')
        for entry in plugins:
            if not isinstance(entry, dict):
                continue
            source = (ROOT / source_path(entry)).resolve()
            if not (source / '.claude-plugin' / 'plugin.json').is_file():
                errors.append(f'{label}: source {source_path(entry)} lacks plugin.json')


def check_submodules(errors):
    path = ROOT / '.gitmodules'
    if not path.is_file():
        return
    current = None
    updates = {}
    for raw in path.read_text(encoding='utf-8').splitlines():
        line = raw.strip()
        if line.startswith('[submodule '):
            current = line[len('[submodule '):].rstrip(']').strip('"')
            updates.setdefault(current, None)
        elif current and line.startswith('update'):
            updates[current] = line.partition('=')[2].strip()
    for name, update in updates.items():
        if update != 'none':
            errors.append(f'.gitmodules: submodule {name} must set update = none')


def check_adr_names(errors):
    records = sorted((ROOT / 'docs' / 'agents' / 'adr').glob('*.md'))
    seen = {}
    for path in records:
        if path.name == 'README.md':
            continue
        if not any(pattern.match(path.name) for pattern in ADR_NAMES):
            errors.append(f'docs/agents/adr/{path.name}: filename is neither numbered nor date-based')
        key = path.name.casefold()
        if key in seen:
            errors.append(f'docs/agents/adr/{path.name}: duplicate of {seen[key]}')
        seen[key] = path.name


def check(root=ROOT):
    global ROOT
    ROOT = Path(root).resolve()
    errors = []
    skills = sorted((ROOT / 'skills').glob('*/*/SKILL.md'))
    if not skills:
        errors.append('skills: no skills discovered')
    for skill in skills:
        check_skill(skill, errors)
    check_manifests(errors)
    check_submodules(errors)
    check_adr_names(errors)
    return errors


def main():
    errors = check()
    if errors:
        for error in errors:
            print(error)
        return 1
    skills = len(list((ROOT / 'skills').glob('*/*/SKILL.md')))
    records = len([p for p in (ROOT / 'docs' / 'agents' / 'adr').glob('*.md')
                   if p.name != 'README.md'])
    print(f'Structure check passed: {skills} skills; 4 manifests; {records} ADR filenames; submodules update = none.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
