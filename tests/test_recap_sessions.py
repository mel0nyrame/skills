"""Exercise supported session snapshots without touching a host's real history."""

from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest


SCRIPTS = Path(__file__).resolve().parents[1] / "skills/knowledge/recap/scripts"
sys.path.insert(0, str(SCRIPTS))
import sessions
import workflow


class PiSnapshotTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.path = self.root / "selected session.jsonl"
        self.rows = [
            {"type": "session", "version": 3, "id": "selected"},
            {"type": "message", "id": "a", "parentId": None,
             "message": {"role": "user", "content": "Quote: subagent-notify"}},
            {"type": "message", "id": "b", "parentId": "a",
             "message": {"role": "assistant", "content": "other branch"}},
            {"type": "custom_message", "id": "c", "parentId": "a", "customType": "subagent-notify",
             "content": "worker result", "display": True, "details": {"sessionFile": "worker.jsonl"}},
            {"type": "message", "id": "d", "parentId": "c",
             "message": {"role": "assistant", "stopReason": "stop", "content": [
                 {"type": "thinking", "thinking": "private"}, {"type": "text", "text": "Answer"}]}},
            {"type": "message", "id": "e", "parentId": "d", "message": {"role": "user", "content": "Later"}},
        ]

    def extract(self, cutoff="d", *extra, expected="complete", tail=b""):
        data = "".join(json.dumps(row) + "\n" for row in self.rows).encode() + tail
        self.path.write_bytes(data)
        self.output = self.root / f"out-{len(list(self.root.glob('out-*')))}"
        command = [sys.executable, "-B", str(SCRIPTS / "sessions.py"), "extract", "--host", "pi",
                   "--input", str(self.path), "--session-id", "selected", "--output", str(self.output)]
        if cutoff is not None:
            command.extend(["--through-entry", cutoff])
        result = subprocess.run([*command, *extra], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2 if expected == "error" else 0, result.stdout + result.stderr)
        self.assertEqual(self.path.read_bytes(), data)
        receipt = json.loads((self.output / "receipt.json").read_text(encoding="utf-8"))
        self.assertEqual(receipt["status"], expected, receipt)
        if expected != "complete":
            with self.assertRaises(workflow.KnowledgeError):
                workflow.validate_cursor(receipt)
        return receipt

    def records(self):
        return [json.loads(row) for row in (self.output / "records.jsonl").read_text(encoding="utf-8").splitlines()]

    def test_fixed_branch_and_structured_worker_notice(self):
        receipt = self.extract()
        self.assertEqual(receipt["source"]["cutoff_entry_id"], "d")
        self.assertEqual(receipt["skipped_noise"]["worker_notification"], 1)
        self.assertEqual(receipt["visible_messages"], 2)
        self.assertEqual([(r["ordinal"], r["locator"], r["text"]) for r in self.records()],
                         [(1, "entry:a", "Quote: subagent-notify"), (3, "entry:d", "Answer")])
        self.assertIn("entry:d", sessions.show_chunk(self.output / receipt["chunks"][0], 3))
        receipt["represented_by"] = {"topics": ["topics/pi.md"], "sources": ["sources/pi.md"]}
        workflow.validate_cursor(workflow.publication_cursor(receipt))

    def test_delta_requires_unchanged_ancestry_not_file_prefix(self):
        prior = self.extract()
        checkpoint = self.root / "published.json"
        checkpoint.write_text(json.dumps(workflow.publication_cursor(prior)), encoding="utf-8")
        delta = ["--after", "3", "--prior-receipt", str(checkpoint)]
        self.rows[2]["message"]["content"] = "edited sibling"
        receipt = self.extract("e", *delta)
        self.assertTrue(receipt["incremental"]["verified_prefix"])
        self.assertEqual([r["text"] for r in self.records()], ["Later"])
        self.rows[-1]["parentId"] = "b"
        self.extract("e", *delta, expected="error")
        self.rows[-1]["parentId"] = "d"
        self.rows[1]["message"]["content"] = "changed ancestor"
        self.extract("e", *delta, expected="error")

    def test_unterminated_tail_warns_but_cannot_supply_the_cutoff(self):
        baseline = self.extract()
        tail = b'{"type":"message","id":"f","parentId":"b",'
        receipt = self.extract(tail=tail)
        self.assertEqual(receipt["source"]["tail_bytes"], len(tail))
        self.assertEqual(receipt["source"]["prefix_sha256"], baseline["source"]["prefix_sha256"])
        self.assertTrue(any("unterminated" in warning for warning in receipt["warnings"]))
        self.assertFalse(any("unterminated" in warning for warning in baseline["warnings"]))
        self.extract("f", tail=tail, expected="error")

    def test_pi_rejects_foreign_locators_and_invalid_delta_ordinals(self):
        for option in ("--db", "--home"):
            with self.subTest(option=option):
                receipt = self.extract("d", option, "other", expected="error")
                self.assertIn(option, receipt["errors"][0])
                self.assertIn("--input", receipt["errors"][0])
        for value in ("-2", "-1", "0", "4"):
            with self.subTest(after=value):
                receipt = self.extract("d", "--after", value, expected="error")
                self.assertIn("lineage ordinal", receipt["errors"][0])
                self.assertIn("1..3", receipt["errors"][0])

    def test_identity_cutoff_and_lineage_errors(self):
        self.extract(None, expected="error")
        self.extract("unknown", expected="error")
        self.extract("d", "--through", "3", expected="error")
        for index, field, value in [(0, "id", "worker"), (0, "version", 2), (2, "id", "d"),
                                    (3, "parentId", "missing"), (3, "parentId", "d")]:
            with self.subTest(field=field, value=value):
                old = self.rows[index][field]
                self.rows[index][field] = value
                self.extract(expected="error")
                self.rows[index][field] = old

    def test_tools_and_compaction_are_not_visible_turns(self):
        self.rows.extend([
            {"id": "f", "parentId": "e", "type": "message", "message": {"role": "assistant",
             "content": [{"type": "toolCall", "arguments": {"input": "secret"}}]}},
            {"id": "g", "parentId": "f", "type": "message", "message": {"role": "toolResult",
             "content": [{"type": "text", "text": "returned"}]}},
            {"id": "h", "parentId": "g", "type": "compaction", "summary": "not original text"},
        ])
        receipt = self.extract("h")
        self.assertEqual(receipt["compaction"]["markers"], [7])
        self.assertEqual(receipt["skipped_noise"]["tool_output"], 1)
        self.assertEqual(len(self.records()), 3)
        receipt = self.extract("h", "--include-tools")
        self.assertEqual(receipt["visible_messages"], 3)
        self.assertEqual([(r["role"], r["text"]) for r in self.records()[3:]], [("evidence", "returned")])

    def test_unsupported_or_unread_material_blocks_a_cursor(self):
        self.rows[-1]["message"]["content"] = [{"type": "image", "data": "omitted"}]
        receipt = self.extract("e", expected="partial")
        self.assertEqual(receipt["unread_attachments"], [{"locator": "entry:e", "count": 1}])
        self.rows[-1]["message"]["content"] = [{"type": "future"}]
        self.extract("e", expected="partial")
        self.rows[-1]["type"] = "future"
        self.extract("e", expected="partial")
        self.rows[4]["message"]["stopReason"] = "pending"
        self.extract(expected="partial")


class OpenCodeSnapshotTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.db = self.root / "host.db"
        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.execute("CREATE TABLE session_v2 (id TEXT, parent_id TEXT)")
            conn.execute("INSERT INTO session_v2 VALUES ('selected', NULL)")
            conn.execute("CREATE TABLE session_message (id TEXT, session_id TEXT, type TEXT, seq INTEGER, data TEXT)")
        self.add(4, "user", {"text": "Explain the rule."})
        self.add(7, "assistant", {"content": [{"type": "text", "text": "The rule applies to snapshots."}],
                                  "finish": "stop"})

    def add(self, seq, role, data):
        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.execute("INSERT INTO session_message VALUES (?, 'selected', ?, ?, ?)",
                         (f"message-{seq}", role, seq, json.dumps(data)))

    def extract(self, **overrides):
        args = dict(host="opencode", session_id="selected", db=str(self.db), input=None,
                    home=None, through=None, after=None, prior_receipt=None,
                    include_tools=False, chunk_chars=1000, knowledge_root=str(self.root / "library"),
                    output=str(self.root / f"extract-{len(list(self.root.glob('extract-*')))}"))
        args.update(overrides)
        return sessions.extract(SimpleNamespace(**args))

    def test_event_sequence_gaps_and_late_start_are_not_missing_messages(self):
        receipt = self.extract()
        self.assertEqual(receipt["status"], "complete", receipt["missing"])
        self.assertEqual(receipt["visible_messages"], 2)
        self.assertEqual(receipt["range"]["through"], 7)
        self.assertEqual(receipt["source"]["first_persisted_seq"], 4)
        self.assertEqual(receipt["source"]["sequence_gaps"]["count"], 1)
        records = [json.loads(line) for line in (self.root / "extract-0/records.jsonl").read_text(encoding='utf-8').splitlines()]
        self.assertEqual([r["locator"] for r in records], ["seq:4", "seq:7"])

    def test_range_counts_exclude_prefix_and_suffix_without_counting_tool_parts_as_rows(self):
        prior = self.extract(through=4)
        self.add(12, 'assistant', {'finish': 'stop', 'content': [
            {'type': 'text', 'text': 'An explanation.'},
            {'type': 'tool'}, {'type': 'tool'}]})
        self.add(20, 'idle', {})
        self.add(29, 'user', {'text': 'Outside the cutoff.'})
        receipt = self.extract(after=4, through=20, prior_receipt=str(self.root / 'extract-0/receipt.json'))
        source = receipt['source']
        self.assertEqual(receipt['status'], 'complete', receipt)
        self.assertEqual(source['range_rows'], 3)
        self.assertEqual(source['session_rows'], 5)
        self.assertEqual(source['persisted_rows'], source['session_rows'])
        self.assertEqual(source['excluded_rows'], 2)
        self.assertEqual(source['row_counts'], {'emitted': 2, 'skipped': 1, 'unaccounted': 0})
        self.assertEqual(receipt['skipped_noise']['tool_output'], 2)
        # Old checkpoints lack range counts but retain prefix verification.
        for key in ('range_rows', 'session_rows', 'excluded_rows', 'row_counts'):
            prior['source'].pop(key, None)
        checkpoint = self.root / 'old.json'
        checkpoint.write_text(json.dumps(prior), encoding='utf-8')
        self.assertEqual(self.extract(after=4, through=20, prior_receipt=str(checkpoint))['status'], 'complete')

    def test_range_counts_include_unreadable_and_unsupported_rows(self):
        self.add(12, 'unsupported-host-record', {})
        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.execute("INSERT INTO session_message VALUES ('broken', 'selected', 'user', 20, '{')")
        receipt = self.extract()
        self.assertEqual(receipt['status'], 'partial')
        self.assertEqual(receipt['source']['range_rows'], 4)
        self.assertEqual(receipt['source']['row_counts'], {'emitted': 2, 'skipped': 0, 'unaccounted': 2})

    def test_missing_or_future_cutoff_remains_partial(self):
        for cutoff in (0, 5, 8):
            with self.subTest(cutoff=cutoff):
                self.assertEqual(self.extract(through=cutoff)["status"], "partial")

    def test_duplicate_sequences_and_malformed_records_are_not_complete(self):
        self.add(7, "user", {"text": "Duplicate position"})
        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.execute("INSERT INTO session_message VALUES ('broken', 'selected', 'user', 12, '{')")
        receipt = self.extract()
        self.assertEqual(receipt["status"], "partial")
        self.assertTrue(receipt["errors"])
        self.assertTrue(any('unique' in gap for gap in receipt["missing"]))

    def test_unverified_branch_streaming_attachments_and_unknown_rows_remain_partial(self):
        self.add(12, "assistant", {"content": [{"type": "text", "text": "Still streaming"}]})
        self.add(20, "user", {"text": "See attachment", "files": [{"name": "image"}]})
        self.add(29, "unsupported-host-record", {})
        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.execute("UPDATE session_v2 SET parent_id='parent'")
        receipt = self.extract()
        self.assertEqual(receipt["status"], "partial")
        self.assertTrue(receipt["unread_attachments"])
        self.assertTrue(receipt["unknown_envelopes"])
        self.assertTrue(any("streaming" in gap for gap in receipt["missing"]))
        self.assertTrue(any("branch" in gap for gap in receipt["missing"]))
        self.assertEqual(receipt['source']['row_counts'], {'emitted': 2, 'skipped': 0, 'unaccounted': 3})

    def test_exact_session_id_is_not_a_workspace_directory_name(self):
        receipt = self.extract(session_id='session-workspace-name')
        self.assertEqual(receipt['status'], 'error')
        self.assertIn('Explicit session ID was not found', receipt['errors'])

    def test_tools_are_opt_in_outputs_not_automatic_artifact_recovery(self):
        self.add(12, 'assistant', {'finish': 'stop', 'content': [
            {'type': 'text', 'text': 'A visible explanation.'},
            {'type': 'tool', 'name': 'render', 'state': {
                'input': {'parameters': {'html': '<html>INPUT_ONLY_SENTINEL</html>'}},
                'content': 'Shown page title; no HTML returned.'}}]})
        self.add(15, 'assistant', {'finish': 'stop', 'content': [
            {'type': 'tool', 'state': {'content': 'Returned evidence only.'}}]})
        default = self.extract()
        tools = self.extract(include_tools=True)
        def records(directory):
            return [json.loads(line) for line in (directory / 'records.jsonl').read_text(encoding='utf-8').splitlines()]
        text_only = records(self.root / 'extract-0')
        with_tools = records(self.root / 'extract-1')
        self.assertEqual([r for r in with_tools if r['role'] != 'evidence'], text_only)
        self.assertEqual(default['skipped_noise']['tool_output'], 2)
        self.assertEqual(default['source']['row_counts'], {'emitted': 3, 'skipped': 1, 'unaccounted': 0})
        self.assertEqual(tools['source']['row_counts'], {'emitted': 4, 'skipped': 0, 'unaccounted': 0})
        self.assertEqual(tools['status'], 'complete')
        self.assertIn('Shown page title', next(r['text'] for r in with_tools if r['role'] == 'evidence'))
        self.assertNotIn('INPUT_ONLY_SENTINEL', json.dumps(with_tools))

    def test_old_and_published_cursors_both_verify_incremental_prefix(self):
        prior = self.extract()
        original = self.root / 'extract-0/receipt.json'
        saved_bytes = original.read_bytes()
        prior['incremental']['prior_receipt'] = '/private-user/previous.json'
        published = self.root / 'published.json'
        published.write_text(json.dumps(workflow.publication_cursor(prior)), encoding='utf-8')
        self.assertEqual(original.read_bytes(), saved_bytes)
        self.add(20, 'user', {'text': 'A correction.'})
        for checkpoint in (original, published):
            with self.subTest(checkpoint=checkpoint.name):
                delta = self.extract(after=7, prior_receipt=str(checkpoint))
                self.assertEqual(delta['status'], 'complete')
                self.assertTrue(delta['incremental']['verified_prefix'])
        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.execute('UPDATE session_message SET data=? WHERE seq=4', (json.dumps({'text': 'Changed'}),))
        for checkpoint in (original, published):
            with self.subTest(changed_prefix_checkpoint=checkpoint.name):
                delta = self.extract(after=7, prior_receipt=str(checkpoint))
                self.assertEqual(delta['status'], 'error')
                self.assertTrue(any('changed' in error for error in delta['errors']))

    def test_incremental_event_positions_require_unchanged_previous_prefix(self):
        prior = self.extract()
        prior_path = self.root / "extract-0/receipt.json"
        self.add(20, "user", {"text": "A correction."})
        delta = self.extract(after=7, prior_receipt=str(prior_path))
        self.assertEqual(delta["status"], "complete")
        self.assertEqual(delta["visible_messages"], 1)
        self.assertTrue(delta["incremental"]["verified_prefix"])
        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.execute("UPDATE session_message SET data=? WHERE seq=4", (json.dumps({"text": "Changed"}),))
        changed = self.extract(after=7, prior_receipt=str(prior_path))
        self.assertEqual(changed["status"], "error")
        self.assertTrue(any("changed" in error for error in changed["errors"]))
        self.assertEqual(prior["source"]["persisted_rows"], 2)


    def test_show_chunk_preserves_long_text_and_locators_without_wide_json_lines(self):
        text = 'HEAD ' + '字' * 6000 + ' TAIL_SENTINEL\n\n    indented code\n'
        self.add(12, 'user', {'text': text})
        receipt = self.extract(chunk_chars=24000)
        chunk = self.root / 'extract-0' / receipt['chunks'][0]
        before = {p.name: p.read_bytes() for p in chunk.parent.iterdir()}
        result = subprocess.run([sys.executable, '-B', str(SCRIPTS / 'sessions.py'), 'show', str(chunk)],
            capture_output=True, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('seq:12', result.stdout)
        self.assertIn('HEAD ', result.stdout)
        self.assertIn(' TAIL_SENTINEL', result.stdout)
        self.assertIn('\n    indented code\n', result.stdout)
        self.assertEqual(result.stdout.count('字'), 6000)
        self.assertLessEqual(max(map(len, result.stdout.splitlines())), 160)
        clipped_json = '\n'.join(line[:2000] for line in chunk.read_text(encoding='utf-8').splitlines())
        clipped_text = '\n'.join(line[:2000] for line in result.stdout.splitlines())
        self.assertNotIn('TAIL_SENTINEL', clipped_json)
        self.assertIn('TAIL_SENTINEL', clipped_text)
        self.assertEqual({p.name: p.read_bytes() for p in chunk.parent.iterdir()}, before)

    def test_show_selected_ordinal_keeps_fragment_offsets(self):
        self.add(12, 'user', {'text': 'x' * 250})
        receipt = self.extract(chunk_chars=100)
        chunks = [self.root / 'extract-0' / name for name in receipt['chunks']]
        fragments = []
        for chunk in chunks:
            for record in map(json.loads, chunk.read_text(encoding='utf-8').splitlines()):
                if record['ordinal'] == 12:
                    fragments.append((chunk, record['text_offset']))
        self.assertEqual([offset for _, offset in fragments], [0, 100, 200])
        for chunk, offset in fragments:
            result = subprocess.run([sys.executable, '-B', str(SCRIPTS / 'sessions.py'), 'show', str(chunk),
                '--ordinal', '12'], capture_output=True, encoding='utf-8')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(f'offset={offset}/250', result.stdout)
            self.assertNotIn('Explain the rule.', result.stdout)

    def test_show_rejects_missing_ordinal_and_malformed_records_without_partial_output(self):
        self.extract()
        chunk = self.root / 'extract-0/chunk-0001.jsonl'
        for ordinal, content in [(999, None), (None, chunk.read_text(encoding='utf-8') + '{\n'),
                                 (None, '{"text": "not a chunk record"}\n')]:
            with self.subTest(ordinal=ordinal, content=content):
                if content is not None:
                    chunk.write_text(content, encoding='utf-8')
                args = [sys.executable, '-B', str(SCRIPTS / 'sessions.py'), 'show', str(chunk)]
                if ordinal is not None:
                    args += ['--ordinal', str(ordinal)]
                result = subprocess.run(args, capture_output=True, encoding='utf-8')
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, '')
                self.assertIn('error', json.loads(result.stderr))


if __name__ == "__main__":
    unittest.main()
