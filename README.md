# Software Analysis Lab

**English** · [简体中文](README.zh-CN.md)　|　[CLI guide](docs/cli.md) · [Sample report](examples/upstream/report.md) · [Documentation](docs/README.md)

**Compare product features, trace how the code works and decide what to build.**

Software Analysis Lab is an open-source toolkit for product research and code analysis. Product teams can start with screenshots and help articles. Developers can use the local `salab` CLI to find the relevant code. Both can record their findings in a shared evidence log for review.

## Modules

| Module | What you can do | What you get |
| --- | --- | --- |
| [Product comparison](prompts/README.en.md) | Compare the steps, prerequisites and limits of the same task across products | A feature matrix with sources and open questions |
| [Repository mapping](docs/cli.md) | Find a starting point in an unfamiliar project using paths, configuration and test files | A directory map, likely entry points and test candidates |
| [Source analysis](templates/en/architecture-map.md) | Trace definitions and calls to estimate the impact of a change | File and line references, possible callers and paths to verify |
| [Evidence tracking](templates/en/evidence-log.md) | Separate observations from inferences and open questions | A record of sources and next checks |
| [Product decisions](templates/en/case-report.md) | Weigh user value, cost and risk before adopting, adapting, deferring or dropping a feature | Priorities, rationale and acceptance criteria |
| [AI assistance](docs/cli.md#compose-a-task-prompt) | Generate prompts from the task and project structure for review before sharing with an assistant | Editable instructions and review questions |
| [Reports and handoffs](docs/cli.md#offline-handoffs) | Package a project map and evidence for offline review | A Markdown report, evidence table and file manifest |

## Start with your task

### Compare products without installing anything

Pick a user goal, such as “How do I get a reminder after bookmarking a session?” Compare each product under the same conditions. Saving a session and getting a reminder are separate capabilities.

1. Use steps 00 and 01 of the [analysis prompts](prompts/README.en.md) to define scope and record actions and outcomes.
2. Add each observation and its source to the [evidence log](templates/en/evidence-log.md). With only screenshots or public documentation, skip to steps 05 and 06 for decisions and review.
3. Use the [decision template](templates/en/case-report.md) to explain your recommendation and how to test it. You can also use the [analysis skill](skills/competitor-software-analysis/SKILL.md) with a compatible assistant.

### Analyze code and documents locally

Use Git and Python 3.10 or later. Run the commands below from the repository root after cloning. They work on local files without a model account.

```sh
git clone https://github.com/AmberHan/software-analysis-lab.git
cd software-analysis-lab
python -m salab --help
python -m salab takeover .
```

The dot means the current project. Substitute your own path, for example `python -m salab architecture "../my-app"`. Both `takeover` and `architecture` inspect paths only. Read the relevant code or run tests to confirm behavior.

<details>
<summary>Feature preview · Automated product comparison and source analysis</summary>

These examples require a development build with the new commands and sample files. Check `python -m salab --help` first and run only the commands listed in your version.

**Compare product documents.** Put your baseline product first. This example uses two fictional product descriptions from the repository and produces a feature matrix, evidence IDs and follow-up checks.

```sh
python -m salab compare Atlas=examples/compare/atlas.md Birch=examples/compare/birch.md
```

Substitute your own files using `Name=path`. The report distinguishes claimed support, planned features, explicit lack of support and missing information. If a source is silent about a feature, check it separately.

**Trace the impact of a code change.** Inspect this project's Python source for definitions, call sites and unresolved calls. The second command traces potential callers of `render.cell`.

```sh
python -m salab semantic salab
python -m salab semantic salab --focus render.cell
```

Static analysis leaves the target application and its tests untouched. It can miss dynamic calls. JavaScript and TypeScript analysis also require Node.js and a trusted `typescript.js` file supplied via `--typescript`.

</details>

### Share findings with your team

Run `python -m salab init` to create an empty evidence table. Mark each finding **A confirmed**, **B inferred** or **C unverified**. Include a next check for every C claim. The tool validates the format. Reviewers judge the evidence.

Generate a report with the [sample observations](examples/upstream/evidence.tsv), then substitute your completed `.salab/evidence.tsv`.

```sh
python -m salab report . --evidence examples/upstream/evidence.tsv -o review.md
```

Open `review.md` to see the result. Use a fresh output name each time to preserve earlier reports. Check [permissions and private details](docs/compliance-and-safety.en.md) before sharing.

## Worked examples

- [Product decision · Which rows belong in a filtered export?](cases/filtered-export.md) Turn two observations into clearer labels and acceptance criteria.
- [Code analysis · A successful job and a missing notification](examples/upstream/README.md) Trace a failure to a regression test and identify what remains unverified in production.
- [More cases and exercises](cases/README.md)

## Maintenance and contributions

Project handoff guides, AI coding practices, review and rollback templates moved to [Vibe Coding Standards](https://github.com/AmberHan/vibe-coding-standards). [Find a moved file](docs/maintenance.md). This repository maintains the analysis tools and cases using [our local maintenance workflow](CONTRIBUTING.md#maintenance-workflow).

Explore the [module guide](docs/modules.md#english-guide-for-contributors) and pick a [starter task](ROADMAP.md). Maintainers review changes flagged by the [weekly upstream check](docs/upstream-sync.md) before adopting them.

[Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Report a concern](SECURITY.md) · [MIT license](LICENSE)
