# When a green job loses the notification

[简体中文](README.zh-CN.md) · [Evidence TSV](evidence.tsv) · [Generated report](report.md) · [CLI](../../docs/cli.md)

**Decision** — Send known updates even when another lookup fails. Keep the job failed so the incomplete check is visible.

## What went wrong

At `26468f4`, the weekly job turned off error handling before reading the checker exit code. That setting remained in force through the issue lookup and creation. A failed lookup looked like a duplicate. A failed creation was followed by an unconditional successful exit. If one repository changed and another timed out, the update branch was skipped entirely.

The [notifier](../../tools/notify-upstreams.sh) now captures the checker status separately, looks for actual update rows and propagates notification errors. The [workflow](../../.github/workflows/upstream-check.yml) runs the same script covered by the tests.

## Reproduce locally

From the repository root in Bash or Git Bash, run the [seven isolated scenarios](../../tests/test_upstreams.sh). Local substitutes stand in for Git and GitHub. No issues are opened.

```sh
bash tests/test_upstreams.sh
python -m salab report . --evidence examples/upstream/evidence.tsv
```

| Scenario | Exit status before | Exit status after | New simulated issues after |
| --- | --- | --- | --- |
| Unchanged | — | 0 | 0 |
| Updated | — | 0 | 1 |
| Duplicate issue | — | 0 | 0 |
| All lookups fail | — | 2 | 0 |
| Update plus failed lookup | 2, no notification | 2 | 1 |
| Issue lookup fails | 0 | 3 | 0 |
| Issue creation fails | 0 | 4 | 0 |

A dash means the old behavior was not measured. Codes 3 and 4 are injected by the test doubles. The test runner itself succeeds only if the seven expectations match.

## Review the result

The [saved report](report.md) inventories the clean tree at `1d2ddb9`. Your checkout will have different counts. To reproduce that snapshot in a fresh directory, use the following from a clone containing that revision.

```sh
git archive -o snapshot.zip 1d2ddb9
python -m zipfile -e snapshot.zip snapshot
python -m salab report snapshot --evidence examples/upstream/evidence.tsv
```

The CLI summarizes paths and formats the reviewer’s evidence. Only the Bash test exercises notification behavior. A real scheduled run and its issue link remain unverified. If duplicate notifications appear, pause the schedule and review the exact-title lookup before re-enabling it.
