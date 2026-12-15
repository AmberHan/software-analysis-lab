# Software Analysis Lab

**English** · [简体中文](README.zh-CN.md) · [Choose a task](docs/tasks.md) · [CLI](docs/cli.md) · [Examples](cases/README.md) · [Contribute](CONTRIBUTING.md) · [MIT](LICENSE)

**Turn an unfamiliar repository into a Markdown handoff.** Find likely entry points, tests and workflows, then record what you observed, what you inferred and what you still need to check.

![Sample salab handoff showing the entry point, test count and next check](assets/demo.svg)

## Try it on this repository

With Python 3.10+ and Git, run the following in a terminal. The last command works offline from the checkout with no installation or AI account.

```sh
git clone https://github.com/AmberHan/software-analysis-lab.git
cd software-analysis-lab
python -m salab takeover .
```

The scanner reads directory entries and leaves project code untouched. It lists **candidate** paths. Review them before running any project commands.

To use `salab` from another directory, run `python -m pip install .` in a virtual environment. See the [command guide](docs/cli.md) for Windows, language options and file exclusions.

| I want to… | Run in the checkout |
| --- | --- |
| Find potential starting points | `python -m salab takeover .` |
| Map folders and manifests | `python -m salab architecture .` |
| Start a private evidence log | `python -m salab init` |
| Save a report with example observations | `python -m salab report . --evidence examples/upstream/evidence.tsv -o review.md` |
| [Prepare an offline handoff](docs/cli.md#offline-handoffs) | `python -m salab report . --evidence examples/upstream/evidence.tsv --bundle .handoff` |
| Check the received files | `python -m salab verify .handoff` |

## A successful job that lost its notification

Our weekly job could report success even when creating a GitHub issue failed. We reproduced the failure with local substitutes and tested the fix under seven conditions. [Read the case](examples/upstream/README.md) · [Inspect the input](examples/upstream/evidence.tsv) · [Open the generated report](examples/upstream/report.md)

| Grade | Example from the review |
| --- | --- |
| **A · Confirmed** | In the simulation, a failed issue creation now returns the injected error code. |
| **B · Inferred** | Maintainers reviewing failed jobs should now see notification errors. |
| **C · Unverified** | Can the hosted job create an issue? Check the next real update and its issue link. |

The CLI formats your evidence and checks its structure. You decide whether the evidence supports the claim.

## Work with an AI assistant or on paper

| Goal | Playbook | Agent skill | Output |
| --- | --- | --- | --- |
| Take over a project | [First week](playbooks/project-takeover/README.en.md) | [Maintenance](skills/project-takeover-maintenance/SKILL.md) | [Handoff](playbooks/project-takeover/templates/takeover-report.en.md) |
| Compare product behavior | [Seven prompts](prompts/README.en.md) | [Product analysis](skills/competitor-software-analysis/SKILL.md) | [Decision report](templates/en/case-report.md) |

Prefer a five-minute exercise? [Decide which rows a CSV export should include](cases/filtered-export.md). Keep private data out of the examples and review the [usage boundaries](docs/compliance-and-safety.en.md).

[Library](docs/README.md) · [Roadmap and starter tasks](ROADMAP.md) · [Changes](CHANGELOG.md) · [Report a concern](SECURITY.md)
