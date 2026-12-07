"""Check skill metadata, plugin manifests, submodule policy, and decision filenames.

The YAML reader supports the flat block subset these files use: top-level keys,
one nested mapping level, quoted or plain scalars, block scalars, and lists that
are skipped as opaque. Inline mappings and lists are reported as unsupported
instead of being guessed, so an unparsed form cannot pass as valid.
"""

import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
SKILL_NAME = re.compile(r'^[a-z0-9][a-z0-9-]*$')
SEMVER = re.compile(r'^\d+\.\d+\.\d+$')
NUMBER = re.compile(r'^[+-]?(?:\d+(?:\.\d*)?|\.\d+)$')
ADR_NAMES = (
    re.compile(r'^\d{4}--[a-z0-9]+(?:-[a-z0-9]+)*\.md$'),
    re.compile(r'^\d{4}-\d{2}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*\.md$'),
)
BLOCK_INDICATORS = ('|', '>', '|-', '>-', '|+', '>+')
MANIFESTS = (
    '.claude-plugin/plugin.json',
    '.codex-plugin/plugin.json',
    '.claude-plugin/marketplace.json',
    '.agents/plugins/marketplace.json',
)


class Scalar:
    __slots__ = ('value', 'kind')

    def __init__(self, value, kind):
        self.value = value
        self.kind = kind


def kind(value):
    if value is None:
        return 'null'
    if isinstance(value, bool):
        return 'boolean'
    if isinstance(value, dict):
        return 'object'
    if isinstance(value, list):
        return 'array'
    if isinstance(value, str):
        return 'string'
    if isinstance(value, (int, float)):
        return 'number'
    return type(value).__name__


def article(word):
    return f'an {word}' if word[0] in 'aeiou' else f'a {word}'


def describe(value):
    if value is None:
        return 'null'
    if isinstance(value, Scalar):
        if value.kind == 'boolean':
            return f'the boolean {str(value.value).lower()}'
        if value.kind == 'string':
            return f'the string {value.value!r}'
        if value.kind == 'number':
            return f'the number {value.value}'
        return article(value.kind)
    return article(kind(value))


def strip_comment(value):
    quote = None
    for index, character in enumerate(value):
        if quote:
            if character == quote:
                quote = None
        elif character in '"\'':
            quote = character
        elif character == '#' and (index == 0 or value[index - 1] in ' \t'):
            return value[:index].rstrip()
    return value


def parse_scalar(raw):
    value = strip_comment(raw.strip())
    if not value:
        return Scalar(None, 'empty')
    if value in BLOCK_INDICATORS:
        return Scalar(value, 'block')
    if value[0] in '"\'':
        if len(value) < 2 or value[-1] != value[0]:
            return Scalar(None, 'unterminated')
        return Scalar(value[1:-1], 'string')
    if value in ('true', 'false'):
        return Scalar(value == 'true', 'boolean')
    if value in ('null', '~'):
        return Scalar(None, 'empty')
    if NUMBER.match(value):
        return Scalar(int(value) if value.lstrip('+-').isdigit() else float(value), 'number')
    if value[0] in '[{':
        return Scalar(None, 'inline collection')
    return Scalar(value, 'string')


def indentation(raw):
    return len(raw) - len(raw.lstrip(' '))


def read_lines(path, label, errors):
    try:
        return path.read_text(encoding='utf-8').splitlines()
    except (OSError, UnicodeDecodeError) as error:
        errors.append(f'{label}: unreadable ({error})')
        return None


def skip_opaque(lines, index, indent):
    while index < len(lines):
        line = lines[index]
        if line.strip() and indentation(line) <= indent:
            break
        index += 1
    return index


def block_value(lines, index, indent):
    content = []
    while index < len(lines):
        line = lines[index]
        if line.strip() and indentation(line) <= indent:
            break
        content.append(line)
        index += 1
    indents = [indentation(line) for line in content if line.strip()]
    margin = min(indents) if indents else 0
    body = [line[margin:] if line.strip() else '' for line in content]
    return body, index


def parse_mapping(lines, index, indent, label, errors):
    result = {}
    while index < len(lines):
        raw = lines[index]
        stripped = raw.strip()
        if not stripped or stripped.startswith('#'):
            index += 1
            continue
        if raw.startswith('\t'):
            errors.append(f'{label}: line {index + 1}: tab indentation is not supported')
            index += 1
            continue
        current = indentation(raw)
        if current < indent:
            break
        if current > indent:
            errors.append(f'{label}: line {index + 1}: unexpected indentation')
            index += 1
            continue
        if stripped.startswith('- '):
            index = skip_opaque(lines, index + 1, current)
            continue
        key, separator, rest = stripped.partition(':')
        key = key.strip()
        if not separator or not key:
            errors.append(f'{label}: line {index + 1}: expected "key: value"')
            index += 1
            continue
        if key in result:
            errors.append(f'{label}: line {index + 1}: duplicate key {key!r}')
        item = parse_scalar(rest)
        index += 1
        if item.kind == 'block':
            body, index = block_value(lines, index, current)
            joiner = '\n' if item.value.startswith('|') else ' '
            result[key] = Scalar(joiner.join(body).strip('\n'), 'string')
        elif item.kind in ('empty', 'unterminated', 'inline collection'):
            if item.kind != 'empty':
                errors.append(f'{label}: line {index}: {key} {item.kind.replace("unterminated", "has an unterminated quoted value").replace("inline collection", "uses an inline mapping or list; use block style so structure can be checked")}')
            result[key] = item
            if index < len(lines) and lines[index].strip() and indentation(lines[index]) > current:
                child = lines[index].strip()
                if child.startswith('- '):
                    index = skip_opaque(lines, index + 1, indentation(lines[index]))
                    result[key] = Scalar(None, 'list')
                else:
                    result[key], index = parse_mapping(
                        lines, index, indentation(lines[index]), label, errors)
        else:
            result[key] = item
    return result, index


def yaml_mapping(path, label, errors):
    lines = read_lines(path, label, errors)
    if lines is None:
        return None
    first = next((line for line in lines if line.strip() and not line.strip().startswith('#')), '')
    if first.strip().startswith(('{', '[')):
        errors.append(f'{label}: root must be a block mapping, not an inline collection')
        return None
    data, _ = parse_mapping(lines, 0, 0, label, errors)
    return data


def frontmatter(path, label, errors):
    lines = read_lines(path, label, errors)
    if lines is None:
        return None
    if not lines or lines[0].strip() != '---':
        errors.append(f'{label}: missing frontmatter')
        return None
    try:
        end = lines.index('---', 1)
    except ValueError:
        errors.append(f'{label}: unterminated frontmatter')
        return None
    fields, _ = parse_mapping(lines[1:end], 0, 0, label, errors)
    return fields


def scalar_field(mapping, key, label, errors):
    item = mapping.get(key)
    if item is None:
        errors.append(f'{label}: missing {key}')
        return None
    if not isinstance(item, Scalar) or item.kind != 'string':
        errors.append(f'{label}: {key} must be a string, got {describe(item)}')
        return None
    if not item.value.strip():
        errors.append(f'{label}: {key} must not be empty')
        return None
    return item.value


def boolean_field(mapping, key, label, errors):
    item = mapping.get(key)
    if item is None:
        errors.append(f'{label}: missing {key}')
        return None
    if not isinstance(item, Scalar) or item.kind != 'boolean':
        errors.append(f'{label}: {key} must be the unquoted boolean true or false, got {describe(item)}')
        return None
    return item.value


def check_skill(root, path, errors):
    skill = path.parent
    label = str(skill.relative_to(root))
    fields = frontmatter(path, f'{label}/SKILL.md', errors)
    if fields is None:
        return
    name = scalar_field(fields, 'name', f'{label}/SKILL.md', errors)
    if name:
        if name != skill.name:
            errors.append(f'{label}/SKILL.md: name {name!r} does not match directory')
        if not SKILL_NAME.match(name):
            errors.append(f'{label}/SKILL.md: invalid name {name!r}')
    description = scalar_field(fields, 'description', f'{label}/SKILL.md', errors)
    if description and len(description) > 1024:
        errors.append(f'{label}/SKILL.md: description exceeds 1024 characters')

    explicit = False
    if 'disable-model-invocation' in fields:
        explicit = boolean_field(fields, 'disable-model-invocation',
                                 f'{label}/SKILL.md', errors) is True

    metadata = skill / 'agents' / 'openai.yaml'
    metadata_label = f'{label}/agents/openai.yaml'
    if not metadata.is_file():
        errors.append(f'{label}: missing agents/openai.yaml')
        return
    document = yaml_mapping(metadata, metadata_label, errors)
    if document is None:
        return
    interface = document.get('interface')
    if isinstance(interface, dict):
        for key in ('display_name', 'short_description'):
            scalar_field(interface, key, f'{metadata_label}: interface', errors)
    elif interface is not None and interface.kind == 'empty':
        errors.append(f'{metadata_label}: missing interface mapping')

    policy = document.get('policy')
    invocation = None
    checked = isinstance(policy, dict) or policy is None
    if isinstance(policy, dict) and 'allow_implicit_invocation' in policy:
        invocation = boolean_field(policy, 'allow_implicit_invocation',
                                   f'{metadata_label}: policy', errors)
        checked = invocation is not None

    if explicit and checked and invocation is not False:
        errors.append(f'{metadata_label}: explicit-only skill must set policy.allow_implicit_invocation: false')


def json_object(path, label, errors):
    try:
        text = path.read_text(encoding='utf-8')
    except (OSError, UnicodeDecodeError) as error:
        errors.append(f'{label}: unreadable ({error})')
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
    item = mapping.get(key)
    if item is None:
        errors.append(f'{label}: missing {key}')
        return None
    if not isinstance(item, str) or not item.strip():
        errors.append(f'{label}: {key} must be a nonempty string, got {describe(item)}')
        return None
    return item


def inside(root, relative):
    target = (root / relative).resolve()
    return target if target.is_relative_to(root) else None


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
        path = inside(root, entry)
        if path is None:
            errors.append(f'{label}: skill root {entry!r} points outside the repository')
        elif not path.is_dir():
            errors.append(f'{label}: missing skill root {entry!r}')
        else:
            paths.append(path)
    return paths


def check_plugin(root, label, data, errors):
    for key in ('name', 'version', 'description', 'license'):
        string_field(data, key, label, errors)
    version = data.get('version')
    if isinstance(version, str) and version and not SEMVER.match(version):
        errors.append(f'{label}: version must be MAJOR.MINOR.PATCH, got {version!r}')
    author = data.get('author')
    if author is None:
        errors.append(f'{label}: missing author')
    elif not isinstance(author, dict):
        errors.append(f'{label}: author must be an object, got {describe(author)}')
    else:
        string_field(author, 'name', f'{label}: author', errors)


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
            path = source
        elif isinstance(source, dict):
            path = string_field(source, 'path', f'{entry_label}.source', errors)
        elif source is None:
            errors.append(f'{entry_label}: missing source')
        else:
            errors.append(f'{entry_label}: source must be a path or an object with path, got {describe(source)}')
        if path is not None:
            target = inside(root, path)
            if target is None:
                errors.append(f'{entry_label}: source {path!r} points outside the repository')
            elif not (target / '.claude-plugin' / 'plugin.json').is_file():
                errors.append(f'{entry_label}: source {path!r} lacks .claude-plugin/plugin.json')
    if plugin_name and not listed:
        errors.append(f'{label}: plugin {plugin_name!r} is not listed')
    return name


def check_manifests(root, errors):
    claude = json_object(root / MANIFESTS[0], MANIFESTS[0], errors)
    codex = json_object(root / MANIFESTS[1], MANIFESTS[1], errors)
    if claude is not None:
        check_plugin(root, MANIFESTS[0], claude, errors)
    if codex is not None:
        check_plugin(root, MANIFESTS[1], codex, errors)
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
            codex_root = inside(root, codex_path)
            if codex_root is None:
                errors.append(f'{MANIFESTS[1]}: skills points outside the repository')
            elif not codex_root.is_dir():
                errors.append(f'{MANIFESTS[1]}: missing skill root {codex_path!r}')
        else:
            errors.append(f'{MANIFESTS[1]}: skills must be a path string, got {describe(codex_path)}')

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
            directory = skill.parent.resolve()
            if not any(directory.is_relative_to(base) for base in claude_roots):
                errors.append(f'{directory.relative_to(root)}: not covered by plugin.json skills')
            if codex_root is not None and not directory.is_relative_to(codex_root):
                errors.append(f'{directory.relative_to(root)}: not covered by the Codex skill root')


def check_submodules(root, errors):
    path = root / '.gitmodules'
    if not path.is_file():
        return 0
    lines = read_lines(path, '.gitmodules', errors)
    if lines is None:
        return 0
    name = None
    updates = {}
    for raw in lines:
        line = raw.strip()
        if line.startswith('[submodule '):
            name = line[len('[submodule '):].rstrip(']').strip().strip('"')
            updates.setdefault(name, None)
        elif name and line.startswith('update'):
            value = line.partition('=')[2]
            updates[name] = strip_comment(value).strip()
    for entry, update in updates.items():
        if update != 'none':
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


def check(root=ROOT):
    root = Path(root).resolve()
    errors = []
    skills = sorted((root / 'skills').glob('*/*/SKILL.md'))
    if not skills:
        errors.append('skills: no skills discovered')
    for skill in skills:
        check_skill(root, skill, errors)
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
    gitmodules = ROOT / '.gitmodules'
    submodules = len([line for line in gitmodules.read_text(encoding='utf-8').splitlines()
                      if line.strip().startswith('[submodule ')]) if gitmodules.is_file() else 0
    print(f'Structure check passed: {skills} skills; {len(MANIFESTS)} manifests; '
          f'{records} ADR filenames; {submodules} submodules update = none.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
