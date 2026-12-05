"""Verify reproducible fixture preparation and historical instruction identity."""

from pathlib import Path
import shutil
import tempfile
import unittest

from scripts import scenario_fixture as fixture


class ScenarioFixtureTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'source'
        self.root.mkdir()
        self.destination = self.root.parent / 'project'
        for name, skill in fixture.SCENARIOS.items():
            relative = Path('tests/fixtures/scenarios') / name
            shutil.copytree(fixture.ROOT / relative, self.root / relative)
            relative = Path('skills/engineering') / skill
            shutil.copytree(fixture.ROOT / relative, self.root / relative)
        fixture.git(self.root, 'init', '-b', 'main')
        self.commit('test: source fixtures')

    def commit(self, message):
        fixture.git(self.root, 'add', '.')
        fixture.git(self.root, '-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid',
                    'commit', '-m', message)

    def test_historical_source_stays_valid_after_new_commit(self):
        manifest = fixture.prepare(self.root, 'prose-generated', self.destination)
        source = self.root / 'skills/engineering/project-prose/SKILL.md'
        source.write_text(source.read_text(encoding='utf-8') + '\nNew instructions.\n', encoding='utf-8')
        self.commit('test: revise current instructions')
        self.assertEqual(fixture.check_source(self.root, self.destination), [])
        historical = self.root.parent / 'historical'
        rebuilt = fixture.prepare(self.root, 'prose-generated', historical, manifest['commit'])
        self.assertEqual(rebuilt, manifest)

    def test_edited_project_output_is_allowed_but_changed_skill_fails(self):
        fixture.prepare(self.root, 'prose-generated', self.destination)
        (self.destination / 'docs/export.md').write_text('Rewritten output.\n', encoding='utf-8')
        self.assertEqual(fixture.check_source(self.root, self.destination), [])
        instruction = self.destination / '.agents/skills/project-prose/SKILL.md'
        instruction.write_text('Different instructions.\n', encoding='utf-8')
        self.assertTrue(fixture.check_source(self.root, self.destination))

    def test_existing_destination_is_preserved(self):
        self.destination.mkdir()
        marker = self.destination / 'keep.txt'
        marker.write_text('Keep me.', encoding='utf-8')
        with self.assertRaises(FileExistsError):
            fixture.prepare(self.root, 'git-review', self.destination)
        self.assertEqual(marker.read_text(encoding='utf-8'), 'Keep me.')


if __name__ == '__main__':
    unittest.main()
