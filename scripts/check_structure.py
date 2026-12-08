"""Check this repository's skill files, plugin packaging, and decision filenames.

YAML is read with PyYAML's SafeLoader so legal block scalars, folded scalars,
and multi-line plain scalars parse without a hand-written reader. Three narrow
extensions apply: YAML 1.2 true/false are the boolean spellings, duplicate keys
are an error, and other YAML 1.1 booleans such as `yes` stay strings. Unknown
tags and invalid YAML are reported, never constructed.

The manifest rules describe this repository's own packaging form. They do not
validate a host schema; host acceptance still needs the host's validator.
"""

import json
from pathlib import Path
import re
import subprocess

try:
    import yaml
except ImportError:  # Reported as an actionable error by the checks.
    yaml = None


ROOT = Path(__file__).resolve().parents[1]
INSTALL_HINT = ('PyYAML is required for the structure check; '
                'install development requirements with '
                '`python3 -m pip install -r requirements-dev.txt`')
SKILL_NAME = re.compile(r'^[a-z0-9][a-z0-9-]*$')
SEMVER = re.compile(r'^\d+\.\d+\.\d+$')
ADR_NAMES = (
    re.compile(r'^\d{4}--[a-z0-9]+(?:-[a-z0-9]+)*\.md$'),
    re.compile(r'^\d{4}-\d{2}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*\.md$'),
)
MANIFESTS = (
    '.claude-plugin/plugin.json',
    '.codex-plugin/plugin.json',
    '.claude-plugin/marketplace.json',
    '.agents/plugins/marketplace.json',
)
BOOLEAN = re.compile(r'^(?:true|True|TRUE|false|False|FALSE)$')
LOADER = None


class DuplicateKey(Exception):
    def __init__(self, key, mark):
        super().__init__(key)
        self.key = key
        self.mark = mark


def loader():
    global LOADER
    if LOADER is not None:
        return LOADER

    class RepositoryLoader(yaml.SafeLoader):
        def construct_boolean(self, node):
            value = self.construct_scalar(node)
            if node.style is not None or not BOOLEAN.fullmatch(value):
                raise yaml.constructor.ConstructorError(
                    None, None, 'expected the unquoted boolean true or false',
                    node.start_mark)
            return value.lower() == 'true'

        def construct_mapping(self, node, deep=False):
            seen = set()
            merged = False
            for key_node, _ in node.value:
                if key_node.tag == 'tag:yaml.org,2002:merge':
                    if merged:
                        raise DuplicateKey('<<', key_node.start_mark)
                    merged = True
                    continue
                try:
                    key = self.construct_object(key_node, deep=True)
                    duplicate = key in seen
                except TypeError:
                    continue
                if duplicate:
                    raise DuplicateKey(key, key_node.start_mark)
                seen.add(key)
            return super().construct_mapping(node, deep=deep)

    resolvers = {character: [entry for entry in entries
                             if entry[0] != 'tag:yaml.org,2002:bool']
                 for character, entries in yaml.SafeLoader.yaml_implicit_resolvers.items()}
    RepositoryLoader.yaml_implicit_resolvers = {
        character: entries for character, entries in resolvers.items() if entries}
    RepositoryLoader.add_implicit_resolver(
        'tag:yaml.org,2002:bool', BOOLEAN, list('tTfF'))
    RepositoryLoader.add_constructor(
        'tag:yaml.org,2002:bool', RepositoryLoader.construct_boolean)
    LOADER = RepositoryLoader
    return LOADER


def article(word):
    return f'an {word}' if word[0] in 'aeiou' else f'a {word}'


def describe(value):
    if value is None:
        return 'null'
    if isinstance(value, bool):
        return f'the boolean {str(value).lower()}'
    if isinstance(value, str):
        return f'the string {value!r}'
    if isinstance(value, list):
        return 'a list' if value else 'an empty list'
    if isinstance(value, dict):
        return 'a mapping'
    if isinstance(value, (int, float)):
        return f'the number {value}'
    return article(type(value).__name__)


def load_yaml(text, label, errors):
    if yaml is None:
        errors.append(f'{label}: {INSTALL_HINT}')
        return None
    try:
        data = yaml.load(text, Loader=loader())
    except DuplicateKey as error:
        errors.append(f'{label}: duplicate key {error.key!r} at line {error.mark.line + 1}')
        return None
    except yaml.YAMLError as error:
        mark = getattr(error, 'problem_mark', None)
        problem = getattr(error, 'problem', None) or str(error).splitlines()[0]
        where = f' at line {mark.line + 1}' if mark is not None else ''
        errors.append(f'{label}: invalid YAML{where}: {problem}')
        return None
    except (ValueError, KeyError) as error:
        errors.append(f'{label}: invalid YAML scalar: {error}')
        return None
    except RecursionError:
        errors.append(f'{label}: YAML nesting is too deep')
        return None
    if data is None:
        return {}
    if not isinstance(data, dict):
        errors.append(f'{label}: root must be a mapping, got {describe(data)}')
        return None
    return data


def read_text(path, label, errors):
    try:
        return path.read_text(encoding='utf-8')
    except (OSError, UnicodeDecodeError) as error:
        errors.append(f'{label}: unreadable ({error})')
        return None


def load_yaml_file(path, label, errors):
    text = read_text(path, label, errors)
    return None if text is None else load_yaml(text, label, errors)


def frontmatter(path, label, errors):
    text = read_text(path, label, errors)
    if text is None:
        return None
    lines = text.splitlines()
    if not lines or lines[0].strip() != '---':
        errors.append(f'{label}: missing frontmatter')
        return None
    for index in range(1, len(lines)):
        if lines[index].rstrip() == '---':
            return load_yaml('\n'.join(lines[1:index]), label, errors)
    errors.append(f'{label}: unterminated frontmatter')
    return None


def boolean_field(mapping, key, label, errors):
    value = mapping.get(key)
    if value is None:
        errors.append(f'{label}: missing {key}')
        return None
    if not isinstance(value, bool):
        errors.append(f'{label}: {key} must be the unquoted boolean true or false, '
                      f'got {describe(value)}')
        return None
    return value


def check_skill(root, path, errors):
    skill = path.parent
    label = str(skill.relative_to(root))
    fields = frontmatter(path, f'{label}/SKILL.md', errors)
    if fields is None:
        return
    name = string_field(fields, 'name', f'{label}/SKILL.md', errors)
    if name:
        if name != skill.name:
            errors.append(f'{label}/SKILL.md: name {name!r} does not match directory')
        if not SKILL_NAME.match(name):
            errors.append(f'{label}/SKILL.md: invalid name {name!r}')
    string_field(fields, 'description', f'{label}/SKILL.md', errors)

    metadata = skill / 'agents' / 'openai.yaml'
    metadata_label = f'{label}/agents/openai.yaml'
    if not metadata.is_file():
        errors.append(f'{label}: missing agents/openai.yaml')
        return
    if inside(root, metadata.relative_to(root), metadata_label, errors) is None:
        return
    document = load_yaml_file(metadata, metadata_label, errors)
    if document is None:
        return
    policy = document.get('policy')
    invocation = None
    if 'policy' in document and not isinstance(policy, dict):
        errors.append(f'{metadata_label}: policy must be a mapping, got {describe(policy)}')
        policy = None
    elif isinstance(policy, dict):
        if 'allow_implicit_invocation' in policy:
            invocation = boolean_field(policy, 'allow_implicit_invocation',
                                       f'{metadata_label}: policy', errors)

    explicit = False
    if 'disable-model-invocation' in fields:
        explicit = boolean_field(fields, 'disable-model-invocation',
                                 f'{label}/SKILL.md', errors) is True
    # The recap routing decision fixes explicit-only invocation across hosts.
    if skill.relative_to(root).as_posix() == 'skills/knowledge/recap' and not explicit:
        errors.append(f'{label}/SKILL.md: recap must set disable-model-invocation: true')
        explicit = True
    if explicit and (policy is None or 'allow_implicit_invocation' not in policy or invocation is True):
        errors.append(f'{metadata_label}: explicit-only skill must set '
                      'policy.allow_implicit_invocation: false')
    elif invocation is False and not explicit:
        errors.append(f'{label}/SKILL.md: set disable-model-invocation: true to match '
                      'agents/openai.yaml policy.allow_implicit_invocation: false')


def json_object(path, label, errors):
    text = read_text(path, label, errors)
    if text is None:
        return None
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        errors.append(f'{label}: invalid JSON ({error.msg} at line {error.lineno})')
        return None
    if data is None:
        errors.append(f'{label}: expected a JSON object, got null')
        return None
    if not isinstance(data, dict):
        errors.append(f'{label}: expected a JSON object, got {describe(data)}')
        return None
    return data


def string_field(mapping, key, label, errors):
    value = mapping.get(key)
    if value is None:
        errors.append(f'{label}: missing {key}')
        return None
    if not isinstance(value, str) or not value.strip():
        errors.append(f'{label}: {key} must be a nonempty string, got {describe(value)}')
        return None
    return value


def inside(root, relative, label, errors):
    try:
        target = (root / relative).resolve()
    except (OSError, RuntimeError, ValueError):
        errors.append(f'{label}: invalid repository path {str(relative)!r}')
        return None
    if not target.is_relative_to(root):
        errors.append(f'{label}: {str(relative)!r} points outside the repository')
        return None
    return target


def skill_roots(root, label, data, errors):
    value = data.get('skills')
    if value is None:
        errors.append(f'{label}: missing skills')
        return []
    if not isinstance(value, list) or not value:
        errors.append(f'{label}: skills must be a nonempty list of paths, got {describe(value)}')
        return []
    paths = []
    for entry in value:
        if not isinstance(entry, str) or not entry.strip():
            errors.append(f'{label}: skills entries must be nonempty strings, got {describe(entry)}')
            continue
        path = inside(root, entry, label, errors)
        if path is None:
            continue
        if not path.is_dir():
            errors.append(f'{label}: missing skill root {entry!r}')
        else:
            paths.append(path)
    return paths


def check_plugin(label, data, errors):
    for key in ('name', 'version'):
        string_field(data, key, label, errors)
    version = data.get('version')
    if isinstance(version, str) and version and not SEMVER.fullmatch(version):
        errors.append(f'{label}: version must be MAJOR.MINOR.PATCH, got {version!r}')


def marketplace(root, label, plugin_name, errors):
    data = json_object(root / label, label, errors)
    if data is None:
        return None
    name = string_field(data, 'name', label, errors)
    plugins = data.get('plugins')
    if not isinstance(plugins, list) or not plugins:
        errors.append(f'{label}: plugins must be a nonempty list of objects, got {describe(plugins)}')
        return name
    listed = False
    for index, entry in enumerate(plugins):
        entry_label = f'{label}: plugins[{index}]'
        if not isinstance(entry, dict):
            errors.append(f'{entry_label} must be an object, got {describe(entry)}')
            continue
        entry_name = string_field(entry, 'name', entry_label, errors)
        if entry_name and plugin_name and entry_name == plugin_name:
            listed = True
        source = entry.get('source')
        path = None
        if isinstance(source, str):
            path = string_field(entry, 'source', entry_label, errors)
        elif isinstance(source, dict):
            path = string_field(source, 'path', f'{entry_label}.source', errors)
        elif source is None:
            errors.append(f'{entry_label}: missing source')
        else:
            errors.append(f'{entry_label}: source must be a path or an object with path, '
                          f'got {describe(source)}')
        if path is not None:
            target = inside(root, path, f'{entry_label}.source', errors)
            if target is None:
                continue
            if not (target / '.claude-plugin' / 'plugin.json').is_file():
                errors.append(f'{entry_label}: source {path!r} lacks .claude-plugin/plugin.json')
            elif entry_name == plugin_name and target != root:
                errors.append(f'{entry_label}: source for the repository plugin must resolve to the repository root')
    if plugin_name and not listed:
        errors.append(f'{label}: plugin {plugin_name!r} is not listed')
    return name


def check_manifests(root, errors):
    claude = json_object(root / MANIFESTS[0], MANIFESTS[0], errors)
    codex = json_object(root / MANIFESTS[1], MANIFESTS[1], errors)
    if claude is not None:
        check_plugin(MANIFESTS[0], claude, errors)
    if codex is not None:
        check_plugin(MANIFESTS[1], codex, errors)
    claude_name = claude.get('name') if claude else None
    codex_name = codex.get('name') if codex else None
    if isinstance(claude_name, str) and isinstance(codex_name, str):
        if claude_name != codex_name:
            errors.append('plugin manifests: names differ')
    claude_version = claude.get('version') if claude else None
    codex_version = codex.get('version') if codex else None
    if isinstance(claude_version, str) and isinstance(codex_version, str):
        if claude_version != codex_version:
            errors.append('plugin manifests: versions differ')

    claude_roots = skill_roots(root, MANIFESTS[0], claude, errors) if claude else []
    codex_root = None
    if codex is not None:
        codex_path = codex.get('skills')
        if isinstance(codex_path, str) and codex_path.strip():
            codex_root = inside(root, codex_path, f'{MANIFESTS[1]}: skills', errors)
            if codex_root is not None and not codex_root.is_dir():
                errors.append(f'{MANIFESTS[1]}: missing skill root {codex_path!r}')
        else:
            errors.append(f'{MANIFESTS[1]}: skills must be a path string, '
                          f'got {describe(codex_path)}')

    market_names = []
    for label in MANIFESTS[2:]:
        name = marketplace(root, label, claude_name, errors)
        if name:
            market_names.append(name)
    if len(set(market_names)) > 1:
        errors.append('marketplaces: names differ')

    skills = root / 'skills'
    if not skills.is_dir():
        errors.append('skills: directory is missing')
        return
    if claude_roots:
        for category in sorted(skills.iterdir()):
            if category.is_dir() and not any(category.resolve().is_relative_to(base)
                                             for base in claude_roots):
                errors.append(f'skills/{category.name}: category is not a plugin.json skill root')
        for skill in sorted(skills.glob('*/*/SKILL.md')):
            relative = skill.parent.relative_to(root)
            directory = inside(root, relative, str(relative), errors)
            if directory is None:
                continue
            if not any(directory.is_relative_to(base) for base in claude_roots):
                errors.append(f'{relative}: not covered by plugin.json skills')
            if codex_root is not None and not directory.is_relative_to(codex_root):
                errors.append(f'{relative}: not covered by the Codex skill root')


def check_submodules(root, errors):
    path = root / '.gitmodules'
    if not path.is_file():
        return 0
    try:
        result = subprocess.run(
            ['git', 'config', '--no-includes', '--null', '--file', str(path),
             '--get-regexp', r'^submodule\.'],
            encoding='utf-8', capture_output=True, check=False)
    except (OSError, UnicodeError) as error:
        errors.append(f'.gitmodules: unable to read Git configuration ({error})')
        return 0
    if result.returncode == 1 and not result.stderr:
        return 0
    if result.returncode:
        errors.append(f'.gitmodules: invalid Git configuration ({result.stderr.strip()})')
        return 0
    updates = {}
    for record in result.stdout.split('\0'):
        if not record:
            continue
        key, _, value = record.partition('\n')
        section, _, option = key.rpartition('.')
        if not section.startswith('submodule.'):
            continue
        values = updates.setdefault(section.removeprefix('submodule.'), [])
        if option == 'update':
            values.append(value)
    for entry, values in updates.items():
        if not values or any(value != 'none' for value in values):
            errors.append(f'.gitmodules: submodule {entry} must set update = none')
    return len(updates)


def check_adr_names(root, errors):
    directory = root / 'docs' / 'agents' / 'adr'
    if not directory.is_dir():
        errors.append('docs/agents/adr: directory is missing')
        return 0
    records = [path for path in sorted(directory.glob('*.md')) if path.name != 'README.md']
    if not records:
        errors.append('docs/agents/adr: no decision records found')
    seen = {}
    for path in records:
        if not any(pattern.match(path.name) for pattern in ADR_NAMES):
            errors.append(f'docs/agents/adr/{path.name}: filename is neither numbered nor date-based')
        key = path.name.casefold()
        if key in seen:
            errors.append(f'docs/agents/adr/{path.name}: duplicate of {seen[key]}')
        seen[key] = path.name
    return len(records)


def check_licenses(root, skills, errors):
    repository_license = read_text(root / 'LICENSE', 'LICENSE', errors)
    for skill in skills:
        path = skill.parent / 'LICENSE'
        relative = path.relative_to(root)
        if inside(root, relative, str(relative), errors) is None:
            continue
        license_text = read_text(path, str(relative), errors)
        if (license_text is not None and repository_license is not None
                and not (skill.parent / 'NOTICE.md').is_file()
                and license_text != repository_license):
            errors.append(f'{relative}: use the root LICENSE for original skills or include an attribution notice')


def check(root=ROOT):
    root = Path(root).resolve()
    if yaml is None:
        return [INSTALL_HINT]
    errors = []
    skills = sorted((root / 'skills').glob('*/*/SKILL.md'))
    if not skills:
        errors.append('skills: no skills discovered')
    for skill in skills:
        relative = skill.relative_to(root)
        if inside(root, relative, str(relative), errors) is not None:
            check_skill(root, skill, errors)
    for metadata in (root / 'skills').glob('*/*/agents/openai.yaml'):
        skill = metadata.parent.parent / 'SKILL.md'
        if not skill.is_file():
            errors.append(f'{skill.relative_to(root)}: missing for agents/openai.yaml')
    check_licenses(root, skills, errors)
    check_manifests(root, errors)
    check_submodules(root, errors)
    check_adr_names(root, errors)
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
    print(f'Structure check passed: {skills} skills; {len(MANIFESTS)} manifests; '
          f'{records} ADR filenames; submodule update policy.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
