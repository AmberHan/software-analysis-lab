# Taking over Software Analysis Lab

[简体中文](repo-handoff.zh-CN.md) · [Home](../README.md)

**First change** — Fix a broken guide link. Keep the weekly upstream job untouched.

## Baseline

Run these commands from a clean checkout. Record the revision and actual output in a [handoff report](../playbooks/project-takeover/templates/takeover-report.en.md).

```sh
git rev-parse --short HEAD
python tools/check_repo.py
python -m unittest discover -s tests
```

Expect a revision, a Markdown count and passing tests. Use Python 3.10+ and Git. These checks run offline. A result on your own machine is still unknown until you run them.

## Map

| Grade | Path through the repository | What to check |
| --- | --- | --- |
| A | [Validation workflow](../.github/workflows/validate.yml) → [repository checks](../tools/check_repo.py) | The checker reads tracked paths. Stage new pages before checking their links. |
| A | [Weekly workflow](../.github/workflows/upstream-check.yml) → [Bash script](../tools/check-upstreams.sh) → [registry](../registry/upstreams.tsv) | The script queries upstreams. The workflow can open an issue. Neither is required for a documentation fix. |
| C | A successful local check guarantees the PR can merge. | Check the repository's required reviews and checks with a maintainer. |

## Small change and rollback

Correct one link, stage the page, repeat the baseline and open the link in the rendered preview. Inspect `git diff --cached`. Keep the fix in one commit so it can be reverted independently.
