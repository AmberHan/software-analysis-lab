# Review before merging

[简体中文](../merge-gate.md) · [Task specification](task-spec.md)

## Automated checks

- [ ] Verification commands ran and passed.
- [ ] The changed files match the approved scope.
- [ ] Existing checks still cover the same behaviors.
- [ ] The project’s dependency and sensitive-data checks passed, where configured.

## Review

- [ ] The [change review](../change-review.md) records a reproducible check for the critical assumption and identifies open questions.
- [ ] The diff meets each acceptance criterion.
- [ ] A reviewer can explain the change and its failure modes.
- [ ] The rollback procedure is clear.
- [ ] A second reviewer examined high-impact changes.
- [ ] Skipped checks and unresolved risks are documented.

Record the reviewer, specification link, commands, results and decision.
