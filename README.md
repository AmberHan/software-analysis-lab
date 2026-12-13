# Software Analysis Lab

**English** · [简体中文](README.zh-CN.md)　|　[Examples](cases/README.md) · [Library](docs/README.md) · [MIT](LICENSE)

**What does this product actually do? What can I safely change in a codebase I just inherited?**

Two Markdown playbooks for product teams and maintainers. Use the prompts with an AI assistant or fill in the reports yourself. Every recommendation links back to an observation, an inference or a question you can test.

| Your goal | Start here | See a finished example | Take a template |
| --- | --- | --- | --- |
| Decide which product behavior to adopt | [Product analysis](prompts/README.en.md) | [Filtered CSV export](cases/filtered-export.md) | [Decision report](templates/en/case-report.md) |
| Make the first change in an unfamiliar repo | [Project takeover](playbooks/project-takeover/README.en.md) | [This repo's handoff](cases/repo-handoff.md) | [Handoff report](playbooks/project-takeover/templates/takeover-report.en.md) |

## Try it in a minute

A table has three rows. You filter it down to two, click **Export CSV** and get two rows. **Where did the filtering happen?**

Copy this self-contained prompt into your assistant, or [solve it on paper](cases/filtered-export.md). No installation needed.

```text
E01  The filtered view shows IDs 11 and 13.
E02  The export contains 11 and 13.
E03  Clearing the filter exports 11, 12 and 13.
E04  A setting reads export_scope = current_view.

Review the claim "The server filters the export, so it cannot export all rows."
Separate A (observed), B (inferred) and C (unverified) claims.
Cite evidence IDs, identify a contradiction and propose one acceptance test
for an export button. Use only the evidence above.
```

| Grade | What you can write in the report |
| --- | --- |
| **A · Confirmed** | The first file contains exactly the two visible IDs. E01 and E02 agree. |
| **B · Inferred** | The current view likely sets the default scope. E01–E04 support this. |
| **C · Unverified** | The server performs the filtering. Check the export handler in an authorized implementation. |

E03 disproves the claim that exporting all rows is impossible. That's enough to design a better label and a test, even while the implementation remains unknown.

## Use it on your own project

1. **Choose a decision.** Name the behavior you need to understand or the first change you want to ship. Set [scope and permissions](docs/compliance-and-safety.en.md).
2. **Keep an [evidence log](templates/en/evidence-log.md).** Cite the source of each claim. For C, write down the smallest check that could settle it.
3. **Review the decision.** Challenge the strongest assumption. Attach an acceptance test to a feature proposal or a rollback step to a maintenance change.

Using a coding agent? Point it to the [product analysis skill](skills/competitor-software-analysis/SKILL.md) or [maintenance skill](skills/project-takeover-maintenance/SKILL.md) and specify your output language. The [library](docs/README.md) also indexes advanced Chinese-language material.

## Contribute

A good first contribution is a small fictional example where a plausible conclusion turns out to be wrong. Include the input, your evidence grades and the check that changed your mind. Keep real reports, captures, credentials and third-party assets private.

[Contribution guide](CONTRIBUTING.md) · [Browse examples](cases/README.md) · [MIT license](LICENSE)
