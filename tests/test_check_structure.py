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


def skill_md(name='sample', description='Use when testing structure.'):
    return f'---\nname: {name}\ndescription: {description}\n---\n\n# Sample\n'


def openai_yaml(implicit=True):
    return ('interface:\n  display_name: "Sample"\n'
            '  short_description: "Sample skill"\n'
            '  default_prompt: "Use $sample."\n'
            'policy:\n  allow_implicit_invocation: '
            f'{"true" if implicit else "false"}\n')


def plugin(name='sample-plugin', version='0.1.0', skills=None):
    return {
        'name': name,
        'version': version,
        'description': 'Sample plugin.',
        'author': {'name': 'sample'},
        'license': 'MIT',
        'skills': skills if skills is not None else ['./skills/'],
    }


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

    def write_manifests(self, claude=None, codex=None, market=None):
        claude = claude if claude is not None else plugin()
        codex = codex if codex is not None else plugin()
        codex['skills'] = './skills/'
        market = market if market is not None else {
            'name': 'sample-marketplace',
            'plugins': [{'name': claude['name'], 'source': './'}],
        }
        agents_market = {
            'name': market.get('name', 'sample-marketplace'),
            'plugins': [{'name': claude['name'],
                         'source': {'source': 'local', 'path': './'}}],
        }
        for relative, data in (('.claude-plugin/plugin.json', claude),
                               ('.codex-plugin/plugin.json', codex),
                               ('.claude-plugin/marketplace.json', market),
                               ('.agents/plugins/marketplace.json', agents_market)):
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(data), encoding='utf-8')

    def errors(self):
        return STRUCTURE.check(self.root)

    def test_valid_tree_passes(self):
        self.assertEqual(self.errors(), [])

    def test_skill_name_must_match_directory(self):
        (self.skill / 'SKILL.md').write_text(skill_md(name='other'), encoding='utf-8')
        self.assertTrue(any('does not match directory' in e for e in self.errors()))

    def test_skill_requires_finite_description(self):
        (self.skill / 'SKILL.md').write_text(skill_md(description='x' * 1025), encoding='utf-8')
        self.assertTrue(any('1024' in e for e in self.errors()))

    def test_skill_requires_host_metadata(self):
        (self.skill / 'agents' / 'openai.yaml').unlink()
        self.assertTrue(any('openai.yaml' in e for e in self.errors()))

    def test_invocation_policy_must_be_boolean(self):
        (self.skill / 'agents' / 'openai.yaml').write_text(
            openai_yaml().replace('true', 'yes'), encoding='utf-8')
        self.assertTrue(any('allow_implicit_invocation' in e for e in self.errors()))

    def test_explicit_only_skill_disables_implicit_invocation(self):
        (self.skill / 'SKILL.md').write_text(
            skill_md().replace('---\n\n# Sample', 'disable-model-invocation: true\n---\n\n# Sample'),
            encoding='utf-8')
        self.assertTrue(any('explicit-only' in e for e in self.errors()))

    def test_manifest_versions_must_match(self):
        self.write_manifests(codex=plugin(version='0.2.0'))
        self.assertTrue(any('versions differ' in e for e in self.errors()))

    def test_skill_must_be_under_declared_roots(self):
        self.write_manifests(claude=plugin(skills=['./skills/thinking/']))
        self.assertTrue(any('not covered by plugin.json' in e for e in self.errors()))

    def test_marketplace_must_list_plugin(self):
        self.write_manifests(market={'name': 'sample-marketplace',
                                     'plugins': [{'name': 'other', 'source': './'}]})
        self.assertTrue(any('plugin name is not listed' in e for e in self.errors()))

    def test_marketplace_source_must_exist(self):
        self.write_manifests(market={'name': 'sample-marketplace',
                                     'plugins': [{'name': 'sample-plugin',
                                                  'source': './missing'}]})
        self.assertTrue(any('lacks plugin.json' in e for e in self.errors()))

    def test_unlisted_category_fails(self):
        (self.root / 'skills' / 'other').mkdir()
        self.write_manifests(claude=plugin(skills=['./skills/engineering/']))
        self.assertTrue(any('category is not a plugin.json skill root' in e
                            for e in self.errors()))

    def test_submodules_must_stay_unchecked_out(self):
        (self.root / '.gitmodules').write_text(
            '[submodule "upstream"]\n\tpath = skills/upstream\n'
            '\turl = https://example.invalid/upstream.git\n\tupdate = checkout\n',
            encoding='utf-8')
        self.assertTrue(any('update = none' in e for e in self.errors()))

    def test_adr_filenames_are_conventional_and_unique(self):
        adr = self.root / 'docs' / 'agents' / 'adr'
        (adr / 'misc.md').write_text('# Misc\n', encoding='utf-8')
        (adr / '0001--SAMPLE.md').write_text('# Duplicate\n', encoding='utf-8')
        errors = self.errors()
        self.assertTrue(any('neither numbered nor date-based' in e for e in errors))
        self.assertTrue(any('duplicate' in e for e in errors))

    def test_repository_passes(self):
        root = Path(__file__).resolve().parents[1]
        self.assertEqual(STRUCTURE.check(root), [])


if __name__ == '__main__':
    unittest.main()
