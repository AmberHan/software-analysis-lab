# Contributing

[简体中文](CONTRIBUTING.zh-CN.md) · [Home](README.md)

You can write an issue, commit or pull request in English or Chinese.

Use your own Git identity. For research tasks, include the task ID on the [handoff page](AGENTS.md) and review the [adoption criteria](docs/skill-evaluation.md).

## Maintenance workflow

We follow [Vibe Coding Standards at 84a7575](https://github.com/AmberHan/vibe-coding-standards/tree/84a7575115d3990ad6b141003ef9c167ba627d4a). Propose reusable practices and handoff templates in the [standards repository](https://github.com/AmberHan/vibe-coding-standards/issues). Keep analysis tools, cases, evidence formats and local checks here. See the [migration table](docs/maintenance.md) for moved files.

1. **Plan.** Use the [task brief](https://github.com/AmberHan/vibe-coding-standards/blob/84a7575115d3990ad6b141003ef9c167ba627d4a/templates/en/task-spec.md) to state the problem, behavior to preserve, exclusions, acceptance input and rollback trigger. For cross-module changes, identify files and callers on the [module map](docs/modules.md).
2. **Edit.** Reproduce a bug and add a regression test. Before a refactor, capture output, exit codes and file effects for the same input. Update affected documentation in both languages.
3. **Review.** Check the [merge criteria](https://github.com/AmberHan/vibe-coding-standards/blob/84a7575115d3990ad6b141003ef9c167ba627d4a/templates/en/merge-gate.md) and [local PR template](.github/PULL_REQUEST_TEMPLATE.md). Record the diff, counterexample, results and reasons for skips. Reviewers assess gaps and mark open questions.
4. **After merging.** Check [Validate](.github/workflows/validate.yml). If compatibility breaks, revert the isolated change and replay the original case. Preserve originals and check that old data remains readable when formats change.

For example, generate a report with the sample evidence, then try writing another report to the same path. The first run should write the report. The second should exit with code 2 and leave the existing file byte-for-byte intact. The [smoke check](tools/verify_salab.py) exercises this case.

**Updating the standards.** Review the [changes since adoption](https://github.com/AmberHan/vibe-coding-standards/compare/84a7575115d3990ad6b141003ef9c167ba627d4a...main). Apply relevant updates in a separate change, revising both contributor guides and local checks together. Upstream edits do not change this repository or its offline behavior automatically.

## Pick a small change

- **Example** — Use fictional inputs. Include one observation, one tempting inference and the evidence that would settle it. See the [CSV exercise](cases/filtered-export.md).
- **Prompt** — Show the old and new result on the same sanitized input. Explain which error the change prevents.
- **Translation** — Link both languages. Keep the same evidence grades, commands and file names. Update the [library](docs/README.md) for new guides.
- **Tooling** — Add a regression test for a bug. Keep offline checks independent of the weekly network job.

Start a focused branch from `main`. Stage only the files you intend to share. Do not include private reports, samples, raw logs, credentials or third-party assets. Read the [usage boundaries](docs/compliance-and-safety.en.md) first.

## Check your work

From the repository root, use Git and Python 3.10+ with the standard library. Use `python3` if needed. Stage new files first. The checker reads working copies of Git-tracked paths.

```sh
python tools/check_repo.py
python -m unittest discover -s tests
python tools/verify_salab.py
git diff --cached --check
git diff --cached
```

These commands and CI replace `scripts/verify.sh` in the generic templates. The smoke check exercises initialization, inventory, Chinese report output and overwrite protection. It writes to the ignored `.salab/` directory.

The checker covers inline local Markdown paths, skill names and descriptions, and the upstream table. Preview both language paths yourself. External sites and heading anchors are outside the check. For shell changes, run the syntax commands in [Validate](.github/workflows/validate.yml) with Bash or Git Bash.

## Commits and pull requests

Follow [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/). This project uses `type(scope): summary`. Scope is optional. Use lowercase ASCII letters, digits and `._/-` in scopes, starting with a letter or digit. Put a single space after the ASCII colon. Use `!` before it for breaking changes and explain the migration in the body.

```text
docs(cases): explain filtered CSV exports
fix(prompts): 补齐优化目标和基线占位符
ci: validate local Markdown links
```

Allowed types are `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore` and `revert`. Keep one purpose per commit. Explain why the change is useful and how you verified it.

Check a title without installing anything extra.

```sh
python tools/check_title.py --title "docs(cases): explain filtered CSV exports"
```

For optional local checks, inspect `git config --show-origin --get core.hooksPath` and any existing hooks first. If you already use hooks, integrate the [commit-msg script](.githooks/commit-msg) with them. Otherwise enable it for this clone with `git config --local core.hooksPath .githooks`. Remove that setting with `git config --local --unset core.hooksPath`.

Open a PR with a title in the same format. Include a before/after example, checks run and any skipped checks. CI checks PR titles and validates the new non-merge commits on each push to main. Git-generated reverts are allowed. Squash autosquash commits before merging. Push checks run after the push. To preview the range locally, use `python tools/check_title.py --since BASE_SHA` with the full 40-character base hash.

Run `bash tests/test_upstreams.sh` for offline checks of branch selection and notifications. For CLI changes, compare the installed command with `python -m salab` from the checkout. See [starter tasks](ROADMAP.md).
