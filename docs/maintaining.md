# Repository checks and reviews

English | [简体中文](maintaining.zh.md)

## Checks

Install [development dependencies](../requirements-dev.txt) in your local Python environment. Run these commands from the repository root:

```sh
python3 -m pip install -r requirements-dev.txt
python3 -B -m scripts.check_repository
python3 -B -m scripts.check_pr_body --body-file /tmp/pr-body.md
```

The [shared runner](../scripts/check_repository.py) runs regression tests, ADR validation, documentation checks, and structure checks in order, stopping at the first nonzero exit code. It uses the invoking Python interpreter and the repository root as each child process's working directory. Each child receives `PYTHONUTF8=0` and `PYTHONIOENCODING=utf-8`: locale-dependent defaults remain covered while Python standard streams use UTF-8. The parent environment is unchanged. Direct checker commands remain available for focused work but do not set this shared environment automatically.

For a focused iteration, use the same runner to retain the shared encoding environment:

```sh
python3 -B -m scripts.check_repository --test-pattern 'test_check_adr.py'
python3 -B -m scripts.check_repository --test-pattern 'test_recap_workflow.py' --test-name revise --test-name resolve
```

`--test-pattern` passes a test-filename glob to unittest discovery (`-p`). Each `--test-name` passes a case-sensitive name substring or glob (`-k`); repeated names match with OR, within the selected files. ADR, documentation, and structure checks still run after the selected tests pass, and any failure still stops later checks. Confirm the reported test count; a mistyped selector may select no tests. A filtered run is not full-suite evidence. Without selectors, the local runner runs all repository checks. Run the unfiltered command before delivery; allow several minutes rather than terminating a healthy run at a short tool timeout.

The [CI workflow](../.github/workflows/tests.yml) runs two jobs on pull requests and pushes to `main` when a change touches root `*.md`, `docs/**`, `skills/**`, `scripts/**`, `tests/**`, `.gitmodules`, `LICENSE`, `requirements-dev.txt`, a plugin directory, or the workflow. The `unittest` job runs the ADR and recap suites plus the structure check on Ubuntu and Windows, keeping `PYTHONUTF8=0` and `PYTHONIOENCODING=utf-8`. The `repository-check` job runs the full runner on Ubuntu, so documentation and decision checks do not repeat on Windows. PR bodies remain local. Unittest discovers files named `test_*.py` and methods named `test_*` under `tests/`. This directory holds bundled script regressions and repository checker tests. Extend the matrix selectors when a new test suite needs both platforms and falls outside the existing patterns.

The documentation checker reads tracked and unignored Markdown. It checks relative inline and reference-definition targets, local Markdown fragments, duplicate heading slugs, and explicit HTML anchors.

Bilingual pairing covers root `README.md` / `README.zh.md` and every Markdown file under `docs/`. The entire `docs/agents/` subtree is excluded from pairing. Each file in scope needs its language counterpart and a reciprocal link.

Fenced examples, inline code, comments, and remote URLs are excluded from link validation. The checker covers the repository's common Markdown forms; it does not render every Markdown extension, fetch remote links, or establish translation accuracy.

The PR checker requires ordered Summary, Evidence, and Merge Danger sections; a visual in Summary; Before/After values; a one-way or two-way Door; and a one-word Blast Radius. Reviewers assess whether the visual represents the diff and the evidence supports its claims. Follow the [PR guide](engineering/pr.md).

## Review

Read [review standards](../CODING_STANDARDS.md) for semantic changes and bounded tool output. Verify obligations and conditions across the main file, conditional references, metadata, and translations. Use existing tests before claiming a checker behaves differently from its documentation.

Keep large API results and command logs outside the response. Extract the fields needed for the current judgment and expand on failures. A concise projection must retain the reviewed commit and evidence links.
