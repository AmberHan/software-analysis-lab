# Contributing

[简体中文](CONTRIBUTING.zh-CN.md) · [Home](README.md)

You can write an issue, commit or pull request in English or Chinese.

Muse and Codex use a shared [handoff page](AGENTS.md) for research requests and review decisions. Other contributors should use their own Git identities.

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
git diff --cached --check
git diff --cached
```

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
