"""Exercise skill metadata, plugin packaging, and decision filenames."""

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'check_structure.py'
SPEC = importlib.util.spec_from_file_location('check_structure', SCRIPT)
STRUCTURE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(STRUCTURE)

if STRUCTURE.yaml is None:
    raise RuntimeError(STRUCTURE.INSTALL_HINT)


def skill_md(name='sample', description='Use when testing structure.', extra=''):
    return f'---\nname: {name}\ndescription: {description}\n{extra}---\n\n# Sample\n'


def openai_yaml(implicit='true', extra=''):
    return ('interface:\n  display_name: "Sample"\n  short_description: "Sample skill"\n'
            f'policy:\n  allow_implicit_invocation: {implicit}\n{extra}')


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
        self.write('LICENSE', 'Example license\n')
        (self.skill / 'LICENSE').write_text('Example license\n', encoding='utf-8')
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
        (skill / 'agents' / 'openai.yaml').write_text(openai_yaml(), encoding='utf-8')
        (skill / 'LICENSE').write_text('Example license\n', encoding='utf-8')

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

    def test_multiline_plain_scalar_is_accepted(self):
        (self.skill / 'SKILL.md').write_text(
            '---\nname: sample\ndescription: Use when\n  testing structure.\n---\n',
            encoding='utf-8')
        self.assertEqual(self.errors(), [])

    def test_block_scalar_with_indent_indicator_is_not_empty(self):
        (self.skill / 'SKILL.md').write_text(
            '---\nname: sample\ndescription: |2\n---\n', encoding='utf-8')
        self.assertError('description must be a nonempty string')
        (self.skill / 'SKILL.md').write_text(
            '---\nname: sample\ndescription: |2\n  kept text\n---\n', encoding='utf-8')
        self.assertEqual(self.errors(), [])

    def test_folded_scalar_is_accepted(self):
        (self.skill / 'SKILL.md').write_text(
            '---\nname: sample\ndescription: >-\n  folded text\n  over lines\n---\n',
            encoding='utf-8')
        self.assertEqual(self.errors(), [])

    def test_frontmatter_block_can_contain_indented_separator(self):
        (self.skill / 'SKILL.md').write_text(
            '---\nname: sample\ndescription: |-\n  ---\n---\n',
            encoding='utf-8')
        self.assertEqual(self.errors(), [])

    def test_explicit_boolean_tags_require_unquoted_yaml_1_2_spelling(self):
        for value in ('yes', 'invalid', '"false"'):
            with self.subTest(value=value):
                (self.skill / 'agents' / 'openai.yaml').write_text(
                    f'policy: {{allow_implicit_invocation: !!bool {value}}}\n',
                    encoding='utf-8')
                self.assertError('expected the unquoted boolean true or false')

    def test_malformed_typed_scalars_are_reported(self):
        for value in ('2026-13-12', '!!int invalid', '!!float invalid'):
            with self.subTest(value=value):
                (self.skill / 'agents' / 'openai.yaml').write_text(
                    f'metadata: {value}\n', encoding='utf-8')
                self.assertError('invalid YAML scalar')

    def test_inline_policy_is_accepted(self):
        (self.skill / 'SKILL.md').write_text(
            skill_md(extra='disable-model-invocation: true\n'), encoding='utf-8')
        (self.skill / 'agents' / 'openai.yaml').write_text(
            'policy: {allow_implicit_invocation: false}\n', encoding='utf-8')
        self.assertEqual(self.errors(), [])

    def test_unrelated_tree_is_ignored(self):
        (self.skill / 'agents' / 'openai.yaml').write_text(
            openai_yaml(extra='dependencies:\n  tools:\n    - type: "mcp"\n'
                              '      value: "sample"\n'),
            encoding='utf-8')
        self.assertEqual(self.errors(), [])

    def test_yaml_1_1_booleans_stay_strings(self):
        for word in ('yes', 'no', 'on', 'off'):
            (self.skill / 'agents' / 'openai.yaml').write_text(
                f'policy:\n  allow_implicit_invocation: {word}\n', encoding='utf-8')
            self.assertError(f'the string {word!r}')
        (self.skill / 'agents' / 'openai.yaml').write_text(
            'policy:\n  allow_implicit_invocation: TRUE\n', encoding='utf-8')
        self.assertEqual(self.errors(), [])

    def test_quoted_boolean_is_rejected(self):
        (self.skill / 'agents' / 'openai.yaml').write_text(
            'policy:\n  allow_implicit_invocation: "false"\n', encoding='utf-8')
        self.assertError("the string 'false'")

    def test_duplicate_key_is_reported(self):
        (self.skill / 'agents' / 'openai.yaml').write_text(
            'interface:\n  display_name: "One"\n  display_name: "Two"\n',
            encoding='utf-8')
        self.assertError("duplicate key 'display_name' at line 3")

    def test_merge_keys_and_flow_roots_are_accepted(self):
        (self.skill / 'SKILL.md').write_text(
            skill_md(extra='disable-model-invocation: true\n'), encoding='utf-8')
        (self.skill / 'agents' / 'openai.yaml').write_text(
            'defaults: &defaults\n  allow_implicit_invocation: false\n'
            'policy:\n  <<: *defaults\n', encoding='utf-8')
        self.assertEqual(self.errors(), [])
        (self.skill / 'agents' / 'openai.yaml').write_text(
            '{policy: {allow_implicit_invocation: false}}', encoding='utf-8')
        self.assertEqual(self.errors(), [])

    def test_unknown_and_python_tags_are_rejected(self):
        (self.skill / 'agents' / 'openai.yaml').write_text(
            'policy: !custom value\n', encoding='utf-8')
        self.assertError('invalid YAML')
        (self.skill / 'agents' / 'openai.yaml').write_text(
            'policy: !!python/object:os.system value\n', encoding='utf-8')
        self.assertError('invalid YAML')

    def test_manifest_root_must_be_an_object(self):
        self.write('.claude-plugin/plugin.json', '[]')
        self.assertError('expected a JSON object, got an empty list')
        self.write('.codex-plugin/plugin.json', '"plugin"')
        self.assertError('got the string')
        self.write('.claude-plugin/marketplace.json', 'null')
        self.assertError('got null')

    def test_plugin_fields_are_typed(self):
        self.write_manifests(claude=plugin(name=['sample']))
        self.assertError('name must be a nonempty string, got a list')
        self.write_manifests(claude=plugin(version=1))
        self.assertError('version must be a nonempty string, got the number 1')
        self.write_manifests(claude=plugin(version='1.0'))
        self.assertError('version must be MAJOR.MINOR.PATCH')

    def test_only_packaging_fields_are_required(self):
        self.write_manifests(claude=plugin(author='sample', license=None, description=None))
        self.assertEqual(self.errors(), [])

    def test_skill_roots_are_typed_and_contained(self):
        self.write_manifests(claude=plugin(skills=[]))
        self.assertError('skills must be a nonempty list of paths, got an empty list')
        self.write_manifests(claude=plugin(skills='./skills/'))
        self.assertError('skills must be a nonempty list of paths, got the string')
        self.write_manifests(claude=plugin(skills=['./skills/', 5]))
        self.assertError('skills entries must be nonempty strings, got the number')
        self.write_manifests(claude=plugin(skills=['../outside']))
        self.assertError('points outside the repository')
        self.add_skill('thinking', 'extra')
        self.write_manifests(claude=plugin(skills=['./skills/engineering']))
        self.assertError('not covered by plugin.json skills')

    def test_codex_skill_root_is_typed(self):
        self.write_manifests(codex=plugin(skills=['./skills/']))
        self.assertError('skills must be a path string, got a list')

    def test_plugin_names_and_versions_match(self):
        self.write_manifests(codex=plugin(name='other-plugin'))
        self.assertError('plugin manifests: names differ')
        self.write_manifests(codex=plugin(version='0.2.0'))
        self.assertError('plugin manifests: versions differ')

    def test_marketplace_plugins_are_typed(self):
        self.write_manifests(claude_market=marketplace(plugins=[]))
        self.assertError('plugins must be a nonempty list of objects, got an empty list')
        self.write_manifests(claude_market=marketplace(plugins='./'))
        self.assertError('plugins must be a nonempty list of objects, got the string')
        self.write_manifests(claude_market=marketplace(plugins=['./']))
        self.assertError('plugins[0] must be an object, got the string')
        self.write_manifests(claude_market=marketplace(plugins=[{'name': 1, 'source': './'}]))
        self.assertError('plugins[0]: name must be a nonempty string, got the number')

    def test_marketplace_sources_are_typed_and_contained(self):
        self.write_manifests(claude_market=marketplace(
            plugins=[{'name': 'sample-plugin', 'source': 3}]))
        self.assertError('source must be a path or an object with path, got the number')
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
        (self.skill / 'SKILL.md').write_text('---\nname: sample\n---\n', encoding='utf-8')
        self.assertError('missing description')

    def test_skill_requires_host_metadata(self):
        (self.skill / 'agents' / 'openai.yaml').unlink()
        self.assertError('missing agents/openai.yaml')

    def test_policy_must_be_a_mapping(self):
        (self.skill / 'agents' / 'openai.yaml').write_text(
            'policy: false\n', encoding='utf-8')
        self.assertError('policy must be a mapping, got the boolean false')

    def test_invalid_boolean_reports_once(self):
        (self.skill / 'SKILL.md').write_text(
            skill_md(extra='disable-model-invocation: true\n'), encoding='utf-8')
        (self.skill / 'agents' / 'openai.yaml').write_text(
            'policy:\n  allow_implicit_invocation: "false"\n', encoding='utf-8')
        errors = self.errors()
        self.assertEqual(len(errors), 1, errors)
        self.assertIn('unquoted boolean', errors[0])

    def test_recap_retains_explicit_invocation_on_both_hosts(self):
        self.add_skill('knowledge', 'recap')
        path = self.root / 'skills/knowledge/recap'
        self.assertError('recap must set disable-model-invocation: true')
        (path / 'SKILL.md').write_text(
            skill_md(name='recap', extra='disable-model-invocation: true\n'),
            encoding='utf-8')
        (path / 'agents/openai.yaml').write_text(
            openai_yaml(implicit='true'), encoding='utf-8')
        self.assertError('explicit-only skill must set policy.allow_implicit_invocation: false')
        (path / 'agents/openai.yaml').write_text(
            openai_yaml(implicit='false'), encoding='utf-8')
        self.assertEqual(self.errors(), [])

    def test_duplicate_merge_keys_are_reported(self):
        (self.skill / 'agents/openai.yaml').write_text(
            'base: &base {allow_implicit_invocation: true}\n'
            'other: &other {allow_implicit_invocation: false}\n'
            'policy:\n  <<: *base\n  <<: *other\n', encoding='utf-8')
        self.assertError("duplicate key '<<'")

    def test_explicit_only_skill_requires_opt_out(self):
        (self.skill / 'SKILL.md').write_text(
            skill_md(extra='disable-model-invocation: true\n'), encoding='utf-8')
        (self.skill / 'agents' / 'openai.yaml').write_text(
            openai_yaml(implicit='true'), encoding='utf-8')
        self.assertError('explicit-only skill must set policy.allow_implicit_invocation: false')
        (self.skill / 'agents' / 'openai.yaml').write_text(
            openai_yaml(implicit='false'), encoding='utf-8')
        self.assertEqual(self.errors(), [])

    def test_codex_opt_out_requires_skill_frontmatter_opt_out(self):
        (self.skill / 'agents' / 'openai.yaml').write_text(
            openai_yaml(implicit='false'), encoding='utf-8')
        for frontmatter in ('', 'disable-model-invocation: false\n'):
            with self.subTest(frontmatter=frontmatter):
                (self.skill / 'SKILL.md').write_text(skill_md(extra=frontmatter), encoding='utf-8')
                self.assertError('set disable-model-invocation: true to match')

    def test_explicit_only_flag_must_be_boolean(self):
        (self.skill / 'SKILL.md').write_text(
            skill_md(extra='disable-model-invocation: "true"\n'), encoding='utf-8')
        self.assertError('unquoted boolean')

    def test_submodules_must_stay_unchecked_out(self):
        self.write('.gitmodules',
                   '[submodule "upstream"]\n\tpath = skills/upstream\n'
                   '\turl = https://example.invalid/upstream.git\n\tupdate = none\n')
        self.assertEqual(self.errors(), [])
        self.write('.gitmodules',
                   '[submodule "upstream"]\n\tpath = skills/upstream\n'
                   '\tupdate = checkout # changed\n')
        self.assertError('must set update = none')

    def test_distinct_skill_license_requires_attribution_notice(self):
        license_file = self.skill / 'LICENSE'
        license_file.write_text('Other license\n', encoding='utf-8')
        self.assertError('use the root LICENSE')
        (self.skill / 'NOTICE.md').write_text('Upstream provenance\n', encoding='utf-8')
        self.assertEqual(self.errors(), [])
        license_file.unlink()
        self.assertError('LICENSE: unreadable')

    def test_submodule_inspection_uses_git_config_syntax(self):
        self.write('.gitmodules',
                   '[SubModule "upstream"]\npath = skills/upstream\n'
                   'UPDATE = "none" ; valid inline comment\n')
        self.assertEqual(self.errors(), [])
        self.write('.gitmodules',
                   '[SubModule "upstream"]\npath = skills/upstream\n'
                   'UPDATE = checkout\nupdate-extra = none\n')
        self.assertError('must set update = none')

    def test_invalid_manifest_path_is_diagnostic(self):
        self.write_manifests(claude=plugin(skills=['bad\0path']))
        self.assertError('invalid repository path')

    def test_symlinked_skill_directory_outside_repository_is_diagnostic(self):
        with tempfile.TemporaryDirectory() as outside:
            other = Path(outside) / 'outside'
            other.mkdir()
            (other / 'SKILL.md').write_text(skill_md(name='outside'), encoding='utf-8')
            try:
                (self.root / 'skills' / 'external').symlink_to(outside, target_is_directory=True)
            except (NotImplementedError, OSError) as error:
                self.skipTest(f'directory symlinks unavailable: {error}')
            self.assertError('points outside the repository')

    def test_empty_and_nested_marketplace_sources_are_rejected(self):
        self.write_manifests(claude_market=marketplace(
            plugins=[{'name': 'sample-plugin', 'source': ''}]))
        self.assertError('source must be a nonempty string')
        self.write('nested/.claude-plugin/plugin.json', '{"name":"unrelated"}')
        self.write_manifests(agents_market=marketplace(
            plugins=[{'name': 'sample-plugin', 'source': {'path': './nested'}}]))
        self.assertError('source for the repository plugin must resolve to the repository root')

    def test_metadata_requires_a_skill_file(self):
        self.add_skill('engineering', 'second')
        (self.skill / 'SKILL.md').unlink()
        self.assertError('missing for agents/openai.yaml')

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
