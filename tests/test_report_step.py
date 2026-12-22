"""Checks that a full report can't quietly end as plain text. Standard library only; run from the repository root.

These show that the step is stated where a model always sees it and that the builder works.
They don't show that a given model follows it: only a run in ChatGPT or Codex does.
"""
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / 'skills'
SHARED = SKILLS / 'querying-noibu-data'
BUILDER = SHARED / 'scripts/build_presentation.py'
GUIDE = SHARED / 'references/build-report.md'
HEADING = '## Finish the report'
# Skills with a board of their own kind: the script each one runs last.
OWN_BUILDER = {'accessibility-audit': 'build_deliverables.py', 'ab-testing': 'build_page.py'}
# Short enough to read in one go. presentation.md, at about 16,000 characters, was searched instead.
GUIDE_LIMIT = 8000

spec = importlib.util.spec_from_file_location('build_presentation', BUILDER)
ui = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ui)


def read(path):
    return path.read_text(encoding='utf-8')


def section(skill):
    text = read(SKILLS / skill / 'SKILL.md')
    if HEADING not in text:
        return ''
    return text.split(HEADING, 1)[1].split('\n## ', 1)[0]


def skeleton(workflow):
    """The input shown in build-report.md, with its placeholders filled in."""
    raw = re.search(r'```json\n(.*?)```', read(GUIDE), re.S).group(1)
    raw = raw.replace('<resolved UUID>', '11111111-1111-4111-8111-111111111111')
    raw = raw.replace('<store domain>', 'example.com').replace("<this skill's name>", workflow)
    raw = raw.replace('"start": "<ISO time with timezone>"', '"start": "2026-01-01T00:00:00Z"')
    raw = raw.replace('"end": "<ISO time with timezone>"', '"end": "2026-01-31T00:00:00Z"')
    raw = raw.replace('<ISO time with timezone>', '2026-01-31T01:00:00Z').replace('<lowercase-letters-digits-hyphens>', 'test-report')
    return json.loads(re.sub(r'<([a-z0-9-]+)>', r'\1', raw))


def build(data, *flags, python=()):
    with tempfile.TemporaryDirectory() as folder:
        source, output = Path(folder) / 'report.json', Path(folder) / 'out/noibu-report.html'
        source.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
        run = subprocess.run([sys.executable, '-B', *python, str(BUILDER), str(source), '--output', str(output), *flags],
                             capture_output=True, text=True, encoding='utf-8', errors='replace')
        return run, read(output) if output.exists() and output.stat().st_size else ''


def buttons(page):
    return [re.sub(r'[^\w ]', '', label).strip() for label in re.findall(r'data-noibu-action="\d+">([^<]+)</button>', page)]


class Instructions(unittest.TestCase):
    def test_every_schedulable_skill_states_the_step_in_its_own_file(self):
        for skill in sorted(ui.SCHEDULABLE):
            script = OWN_BUILDER.get(skill, 'build_presentation.py')
            with self.subTest(skill):
                self.assertIn(script, read(SKILLS / skill / 'SKILL.md'), 'SKILL.md must name the script it ends on')
                if skill != 'ab-testing':
                    self.assertIn('references/build-report.md', section(skill))
                    self.assertIn("don't count", section(skill))

    def test_the_filter_that_lost_the_step_no_longer_does(self):
        # The failed run loaded SKILL.md and searched presentation.md with this filter, keeping 210 characters a line.
        terms = re.compile('issue|performance|fallback|plain|overview', re.I)
        for skill in sorted(ui.SCHEDULABLE - {'ab-testing', 'accessibility-audit'}):
            found = [line[:210] for name in ['presentation.md', 'build-report.md']
                     for line in read(SHARED / 'references' / name).splitlines() if terms.search(line)]
            seen = read(SKILLS / skill / 'SKILL.md') + '\n'.join(found)
            with self.subTest(skill):
                self.assertIn('build_presentation.py', seen)
                self.assertRegex(seen, 'ends with the interactive report and its buttons in the reply')

    def test_the_shared_section_has_one_wording(self):
        plain = {section(skill).strip() for skill in ui.SCHEDULABLE - set(OWN_BUILDER)}
        self.assertEqual(len(plain), 1)

    def test_the_guide_stays_short_and_has_every_step(self):
        guide = read(GUIDE)
        self.assertLess(len(guide), GUIDE_LIMIT)
        for heading in ['Write `report.json`', 'Run the builder', 'Show it in the reply', 'Check before sending', "When it can't be shown"]:
            self.assertIn(heading, guide)


class Builder(unittest.TestCase):
    def test_the_documented_input_builds_for_every_report_type(self):
        for workflow in sorted(ui.SCHEDULABLE - {'ab-testing'}):
            with self.subTest(workflow):
                run, page = build(skeleton(workflow))
                self.assertEqual(run.returncode, 0, run.stderr)
                found = buttons(page)
                for label in ['Investigate', 'Open a Ticket', 'Prepare vendor message', 'Download Report', 'Save to ChatGPT Pages']:
                    self.assertIn(label, found)
                self.assertTrue(any(label.startswith('Schedule') for label in found))

    def test_the_buttons_are_the_ones_the_guide_lists(self):
        for workflow, category, expected, absent in [
                ('tech-diagnosis', 'merchant', {'Investigate', 'Get fix', 'Open a Ticket'}, set()),
                ('tech-diagnosis', 'performance', {'Investigate', 'Get fix', 'Open a Ticket'}, set()),
                ('tech-diagnosis', 'vendor', {'Prepare vendor message'}, {'Investigate', 'Get fix'}),
                ('checkout-analysis', 'merchant', {'Investigate', 'Open a Ticket'}, {'Get fix'}),
                ('checkout-analysis', 'performance', {'Investigate', 'Get fix', 'Open a Ticket'}, set()),
                ('segment-analysis', None, {'Investigate'}, {'Get fix', 'Open a Ticket'})]:
            with self.subTest(f'{workflow}, {category}'):
                data = skeleton(workflow)
                data['findings'] = [f for f in data['findings'] if f['category'] == (category or 'merchant')]
                if category is None:
                    del data['findings'][0]['category']
                _, page = build(data)
                found = set(buttons(page))
                self.assertLessEqual(expected, found)
                self.assertFalse(absent & found)

    def test_the_builder_says_what_is_left_to_do(self):
        run, page = build(skeleton('tech-diagnosis'))
        self.assertIn(f'Buttons in it ({len(buttons(page))}): ', run.stdout)
        self.assertIn('show this file inline in the reply', run.stdout)

    def test_the_standalone_fallback_is_a_whole_page(self):
        run, page = build(skeleton('segment-analysis'), '--standalone')
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertTrue(page.startswith('<!doctype html>'))
        self.assertIn('Investigate', buttons(page))

    def test_it_builds_where_text_files_are_not_utf8_by_default(self):
        # Python before 3.15 on Windows reads and writes text files as cp1252, which has no "↗".
        shim = ("import io, runpy, sys\nreal = io.open\n"
                "def cp1252(file, mode='r', buffering=-1, encoding=None, *a, **k):\n"
                "    return real(file, mode, buffering, 'cp1252' if 'b' not in mode and encoding in (None, 'locale') else encoding, *a, **k)\n"
                "io.open = cp1252\nsys.argv = sys.argv[1:]\nrunpy.run_path(sys.argv[0], run_name='__main__')\n")
        with tempfile.TemporaryDirectory() as folder:
            wrapper = Path(folder) / 'as_windows.py'
            wrapper.write_text(shim, encoding='utf-8')
            data = skeleton('tech-diagnosis')
            data['summary'] = 'Conversion fell 3 pp → 2.1%, mostly on “mobile”.'
            run, page = build(data, python=('-X', 'utf8=0', str(wrapper)))
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn('Investigate ↗', page)
        self.assertIn('3 pp → 2.1%', page)


if __name__ == '__main__':
    unittest.main()
