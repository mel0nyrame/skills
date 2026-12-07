"""Exercise skill metadata, plugin manifests, and decision filenames."""

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'check_structure.py'
SPEC = importlib.util.spec_from_file_location('check_structure', SCRIPT)
STRUCTURE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(STRUCTURE)


def skill_md(name='sample', description='Use when testing structure.', extra=''):
    return f'---\nname: {name}\ndescription: {description}\n{extra}---\n\n# Sample\n'


def openai_yaml(implicit='true', interface=True):
    lines = []
    if interface:
        lines += ['interface:', '  display_name: "Sample"',
                  '  short_description: "Sample skill"',
                  '  default_prompt: "Use $sample."']
    if implicit is not None:
        lines += ['policy:', f'  allow_implicit_invocation: {implicit}']
    return '\n'.join(lines) + '\n'


def plugin(name='sample-plugin', version='0.1.0', **overrides):
    data = {
        'name': name,
        'version': version,
        'description': 'Sample plugin.',
        'author': {'name': 'sample'},
        'license': 'MIT',
        'skills': ['./skills/'],
    }
    data.update(overrides)
    return data


def marketplace(plugin_name='sample-plugin', name='sample-marketplace', **overrides):
    data = {
        'name': name,
        'plugins': [{'name': plugin_name, 'source': './'}],
    }
    data.update(overrides)
    return data


class StructureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.skill = self.root / 'skills' / 'engineering' / 'sample'
        (self.skill / 'agents').mkdir(parents=True)
        (self.skill / 'SKILL.md').write_text(skill_md(), encoding='utf-8')
        (self.skill / 'agents' / 'openai.yaml').write_text(openai_yaml(), encoding='utf-8')
        self.write_manifests()
        adr = self.root / 'docs' / 'agents' / 'adr'
        adr.mkdir(parents=True)
        (adr / '0001--sample.md').write_text('# Sample\n', encoding='utf-8')
        (adr / '2026-01-02-date-topic.md').write_text('# Sample\n', encoding='utf-8')
        (adr / 'README.md').write_text('# Records\n', encoding='utf-8')

    def tearDown(self):
        self.temp.cleanup()

    def add_skill(self, category, name):
        skill = self.root / 'skills' / category / name
        (skill / 'agents').mkdir(parents=True)
        (skill / 'SKILL.md').write_text(skill_md(name=name), encoding='utf-8')
        (skill / 'agents' / 'openai.yaml').write_text(
            openai_yaml().replace('$sample', f'${name}'), encoding='utf-8')

    def write(self, relative, text):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')

    def write_manifests(self, claude=None, codex=None, claude_market=None,
                        agents_market=None):
        claude = claude if claude is not None else plugin()
        codex = codex if codex is not None else plugin(skills='./skills/')
        claude_market = claude_market if claude_market is not None else marketplace()
        agents_market = agents_market if agents_market is not None else {
            'name': claude_market.get('name', 'sample-marketplace'),
            'plugins': [{'name': claude.get('name'),
                         'source': {'source': 'local', 'path': './'}}],
        }
        for relative, data in (('.claude-plugin/plugin.json', claude),
                               ('.codex-plugin/plugin.json', codex),
                               ('.claude-plugin/marketplace.json', claude_market),
                               ('.agents/plugins/marketplace.json', agents_market)):
            self.write(relative, json.dumps(data))

    def errors(self):
        return STRUCTURE.check(self.root)

    def assertError(self, fragment):
        errors = self.errors()
        self.assertTrue(any(fragment in error for error in errors), errors)

    def test_valid_tree_passes(self):
        self.assertEqual(self.errors(), [])

    def test_empty_manifests_are_reported(self):
        for relative in STRUCTURE.MANIFESTS:
            self.write(relative, '{}')
        errors = self.errors()
        self.assertEqual(sum('missing name' in error for error in errors), 4, errors)
        self.assertError('skills must be a path string')

    def test_manifest_root_must_be_an_object(self):
        self.write('.claude-plugin/plugin.json', '[]')
        self.assertError('expected a JSON object, got an array')
        self.write('.codex-plugin/plugin.json', '"plugin"')
        self.assertError('got a string')
        self.write('.claude-plugin/marketplace.json', 'null')
        self.assertError('got null')

    def test_plugin_fields_are_typed(self):
        self.write_manifests(claude=plugin(name=['sample']))
        self.assertError('name must be a nonempty string, got an array')
        self.write_manifests(claude=plugin(version=1))
        self.assertError('version must be a nonempty string, got a number')
        self.write_manifests(claude=plugin(author='sample'))
        self.assertError('author must be an object, got a string')
        self.write_manifests(claude=plugin(author={'name': 3}))
        self.assertError('author: name must be a nonempty string, got a number')

    def test_version_must_be_semver(self):
        self.write_manifests(claude=plugin(version='1.0'), codex=plugin(version='1.0'))
        self.assertError('version must be MAJOR.MINOR.PATCH')

    def test_skill_roots_are_typed_and_contained(self):
        self.write_manifests(claude=plugin(skills='./skills/'))
        self.assertError('skills must be a nonempty list of paths, got a string')
        self.write_manifests(claude=plugin(skills=['./skills/', 5]))
        self.assertError('skills entries must be nonempty strings, got a number')
        self.write_manifests(claude=plugin(skills=['../outside']))
        self.assertError('points outside the repository')
        self.add_skill('thinking', 'extra')
        self.write_manifests(claude=plugin(skills=['./skills/engineering']))
        self.assertError('not covered by plugin.json skills')

    def test_codex_skill_root_is_typed(self):
        self.write_manifests(codex=plugin(skills=['./skills/']))
        self.assertError('skills must be a path string, got an array')

    def test_plugin_names_and_versions_match(self):
        self.write_manifests(codex=plugin(name='other-plugin'))
        self.assertError('plugin manifests: names differ')
        self.write_manifests(codex=plugin(version='0.2.0'))
        self.assertError('plugin manifests: versions differ')

    def test_marketplace_plugins_are_typed(self):
        self.write_manifests(claude_market=marketplace(plugins='./'))
        self.assertError('plugins must be a nonempty list of objects, got a string')
        self.write_manifests(claude_market=marketplace(plugins=['./']))
        self.assertError('plugins[0] must be an object, got a string')
        self.write_manifests(claude_market=marketplace(plugins=[{'name': 1, 'source': './'}]))
        self.assertError('plugins[0]: name must be a nonempty string, got a number')

    def test_marketplace_sources_are_typed_and_contained(self):
        self.write_manifests(claude_market=marketplace(
            plugins=[{'name': 'sample-plugin', 'source': 3}]))
        self.assertError('source must be a path or an object with path, got a number')
        self.write_manifests(claude_market=marketplace(
            plugins=[{'name': 'sample-plugin'}]))
        self.assertError('missing source')
        self.write_manifests(claude_market=marketplace(
            plugins=[{'name': 'sample-plugin', 'source': '/tmp/outside'}]))
        self.assertError('points outside the repository')
        self.write_manifests(claude_market=marketplace(
            plugins=[{'name': 'sample-plugin', 'source': './missing'}]))
        self.assertError('lacks .claude-plugin/plugin.json')

    def test_marketplace_must_list_plugin_and_agree(self):
        self.write_manifests(claude_market=marketplace(plugin_name='other'))
        self.assertError("plugin 'sample-plugin' is not listed")
        self.write_manifests(claude_market=marketplace(name='one'),
                             agents_market=marketplace(name='two'))
        self.assertError('marketplaces: names differ')

    def test_skill_frontmatter_is_typed(self):
        (self.skill / 'SKILL.md').write_text(skill_md(name='other'), encoding='utf-8')
        self.assertError('does not match directory')
        (self.skill / 'SKILL.md').write_text(skill_md(name='Bad_Name'), encoding='utf-8')
        self.assertError('invalid name')
        (self.skill / 'SKILL.md').write_text(skill_md(description='x' * 1025), encoding='utf-8')
        self.assertError('exceeds 1024')
        (self.skill / 'SKILL.md').write_text('---\nname: sample\n---\n', encoding='utf-8')
        self.assertError('missing description')

    def test_skill_requires_host_metadata(self):
        (self.skill / 'agents' / 'openai.yaml').unlink()
        self.assertError('missing agents/openai.yaml')

    def test_interface_keys_are_required_strings(self):
        (self.skill / 'agents' / 'openai.yaml').write_text(
            'interface:\n  display_name: "Sample"\n', encoding='utf-8')
        self.assertError('missing short_description')
        (self.skill / 'agents' / 'openai.yaml').write_text(
            'interface:\n  display_name: 3\n  short_description: "S"\n', encoding='utf-8')
        self.assertError('display_name must be a string, got the number 3')

    def test_interface_values_are_scalars(self):
        (self.skill / 'agents' / 'openai.yaml').write_text(
            'interface:\n  display_name: "Sample"\n  short_description: |\n'
            '    A folded description\n    over two lines.\npolicy:\n'
            '  allow_implicit_invocation: true\n', encoding='utf-8')
        self.assertEqual(self.errors(), [])

    def test_quoted_boolean_is_rejected(self):
        (self.skill / 'agents' / 'openai.yaml').write_text(
            openai_yaml(implicit='"true"'), encoding='utf-8')
        self.assertError('must be the unquoted boolean true or false')

    def test_inline_mapping_is_unsupported_not_guessed(self):
        (self.skill / 'agents' / 'openai.yaml').write_text(
            'interface:\n  display_name: "Sample"\n  short_description: "S"\n'
            'policy: {allow_implicit_invocation: false}\n', encoding='utf-8')
        self.assertError('uses an inline mapping or list; use block style')

    def test_invalid_boolean_reports_once(self):
        (self.skill / 'SKILL.md').write_text(
            skill_md(extra='disable-model-invocation: true\n'), encoding='utf-8')
        (self.skill / 'agents' / 'openai.yaml').write_text(
            openai_yaml(implicit='"false"'), encoding='utf-8')
        errors = self.errors()
        self.assertEqual(len(errors), 1, errors)
        self.assertIn('unquoted boolean', errors[0])

    def test_inline_root_is_rejected(self):
        (self.skill / 'agents' / 'openai.yaml').write_text(
            '{interface: {display_name: Sample}}\n', encoding='utf-8')
        self.assertError('root must be a block mapping')

    def test_duplicate_keys_are_reported(self):
        (self.skill / 'agents' / 'openai.yaml').write_text(
            'interface:\n  display_name: "Sample"\n  display_name: "Other"\n'
            '  short_description: "S"\n', encoding='utf-8')
        self.assertError('duplicate key')

    def test_explicit_only_skill_requires_opt_out(self):
        (self.skill / 'SKILL.md').write_text(
            skill_md(extra='disable-model-invocation: true\n'), encoding='utf-8')
        self.assertError('explicit-only skill must set policy.allow_implicit_invocation: false')
        (self.skill / 'agents' / 'openai.yaml').write_text(
            openai_yaml(implicit='false'), encoding='utf-8')
        self.assertEqual(self.errors(), [])

    def test_explicit_only_flag_must_be_boolean(self):
        (self.skill / 'SKILL.md').write_text(
            skill_md(extra='disable-model-invocation: "true"\n'), encoding='utf-8')
        self.assertError('must be the unquoted boolean true or false')

    def test_submodules_must_stay_unchecked_out(self):
        self.write('.gitmodules',
                   '[submodule "upstream"]\n\tpath = skills/upstream\n'
                   '\turl = https://example.invalid/upstream.git\n\tupdate = none\n')
        self.assertEqual(self.errors(), [])
        self.write('.gitmodules',
                   '[submodule "upstream"]\n\tpath = skills/upstream\n'
                   '\tupdate = checkout # changed\n')
        self.assertError('must set update = none')

    def test_adr_filenames_are_conventional_and_unique(self):
        adr = self.root / 'docs' / 'agents' / 'adr'
        (adr / 'misc.md').write_text('# Misc\n', encoding='utf-8')
        (adr / '0001--SAMPLE.md').write_text('# Duplicate\n', encoding='utf-8')
        self.assertError('neither numbered nor date-based')
        self.assertError('duplicate of 0001--SAMPLE.md')

    def test_missing_records_directory_is_reported(self):
        import shutil
        shutil.rmtree(self.root / 'docs')
        self.assertError('docs/agents/adr: directory is missing')

    def test_repository_passes(self):
        root = Path(__file__).resolve().parents[1]
        self.assertEqual(STRUCTURE.check(root), [])


if __name__ == '__main__':
    unittest.main()
