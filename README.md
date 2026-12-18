# Software Analysis Lab

**English** · [简体中文](README.zh-CN.md)　|　[Quick start](#quick-start) · [CLI guide](docs/cli.md) · [Documentation](docs/README.md)

**Software Analysis Lab helps product and engineering teams with three things: competitive analysis, code reverse engineering and product planning.** See what competitors actually claim to support, reverse-engineer unfamiliar code and app packages, then turn the evidence into a decision about what to build and what to test first. It runs locally and offline, and every finding traces back to a source passage or a line of code.

## Three directions

| Direction | What you have | What you get |
| --- | --- | --- |
| **Competitive analysis** | Product descriptions, help articles, public web pages or app packages | A [comparison with citations](docs/automatic-analysis.md#english-quick-start): who claims support, who doesn't mention it, and whose sources contradict themselves, each finding traceable to the original text. App packages can be [inspected without installing](docs/packages.md#english-quick-start) for name, version, system requirements and resource use. |
| **Code reverse engineering** | An unfamiliar open-source project, a function you're about to change, or an Android / iOS / Windows app package | A [reading list](docs/cli.md) (likely entry points, key directories, existing tests), an [impact report](docs/automatic-analysis.md#english-quick-start) (pick a function, trace its callers and candidate tests down to file and line), and an app package summary. |
| **Product planning** | Evidence from the two directions above, plus your user needs and implementation costs | A grounded trade-off: use the [decision template](templates/en/case-report.md) to state who benefits, what it might cost, how to judge success, and which user task to test next. |

Use any one direction on its own, or chain them: competitive analysis finds the gap, reverse engineering estimates the change impact, product planning sets the investment order.

> **Current capability and plans**　Reverse engineering currently covers source-level caller tracing, repository inventory and app package inspection; **decompilation is planned**, see the [roadmap](ROADMAP.md). Competitive analysis needs materials you provide; it does not discover competitors or operate apps. “Not found” means the documents didn't answer the question, not that the product lacks the feature.

## From inputs to a report

Start with any one of the three inputs. Solid arrows show the path to a decision. Dotted arrows show where prompts, skills and upstream updates can help.

```mermaid
flowchart TD
    A[What you have] --> B[Product information]
    A --> C[App package]
    A --> D[Project source code]

    B --> E[Compare features]
    C --> F[Inspect the package]
    D --> G[Map the code]

    E --> H[Review evidence]
    F --> H
    G --> H

    H --> I[Decide what to build]
    I --> J[Share the report]

    K[AI prompts and skills] -.-> E
    K -.-> G
    K -.-> I

    L[Track open-source updates] -.-> K

    classDef input fill:#e8f1ff,stroke:#5684be,color:#193d68
    classDef outcome fill:#def7ec,stroke:#37917b,color:#105847
    class B,C,D input
    class I,J outcome
```

## Core features

| Feature | What it does |
| --- | --- |
| Product comparison `compare` | Compares product documents or public web pages into a matrix with evidence IDs, marking claimed support, planned, not found and conflicting sources. |
| Package inspection `package` | Reads name, version, system requirements, size and resource use from APK, AAR, APKS, XAPK, IPA, EXE, MSIX and APPX files without installing them. |
| Repository inventory `takeover` / `architecture` | Lists likely entry points, key directories, existing tests and workflows so you know which files to read first. |
| Source semantics `semantic` | Shows function definitions and traces callers and candidate tests for a chosen function; Python works out of the box, JavaScript / TypeScript need extra setup. |
| Evidence and handoff `init` / `report` / `verify` | Grades evidence A (directly observed), B (supported inference) or C (to verify); bundles report and evidence for offline handoff with integrity checks. |
| Prompt composition `prompt` | Composes reviewable AI prompts offline from the task and project clues, optionally attaching local Skill text. |
| Skill updates `update` | Previews and syncs selected Skills and project source, checks versions offline and supports rollback without overwriting local changes. |

This repository also checks [selected open-source projects](registry/upstreams.tsv) weekly; maintainers review changes before updating analysis methods or prompts. See the [module guide](docs/modules.md) for how the commands divide the work.

## Quick start

### Ask an AI assistant

Share the relevant product information with your assistant after removing private details. You can use this prompt without installing anything.

```text
Treat the first product as ours. Compare the others against it feature by feature.
Group equivalent features in the same row and keep each vendor’s original name.
Pick up to three differences that matter most and explain which users they affect.
Cite the source for each finding. If the documents leave a question open, say what to test.
Recommend what to build now and what to defer, and explain why.
```

For more guidance, copy the [step-by-step prompts](prompts/README.en.md). If your assistant can read this repository, ask it to use the [product analysis skill](skills/competitor-software-analysis/SKILL.md) to organize sources, compare features and review findings.

### Run a comparison on your computer

You’ll need Git and Python 3.10 or later. The last command compares three fictional product guides. After cloning, you can run it offline without an AI account.

```sh
git clone https://github.com/AmberHan/software-analysis-lab.git
cd software-analysis-lab
python -m salab compare Atlas=examples/compare/atlas.md Birch=examples/compare/birch.md Cedar=examples/compare/cedar.html
```

Find the CSV export row in the matrix. Atlas explicitly does not support it, while Birch and Cedar both claim support. Follow E004 to see the original passage in Atlas’s guide. A useful next test is to export the same data from Birch and Cedar and compare fields and format.

To use your own materials, put your product first and replace each input with `Name=path`. Use plain text, Markdown or HTML. Transcribe screenshots first. Append `-o comparison.md` to save the results.

<details>
<summary><strong>Inspect an app, explore code or export a report</strong></summary>

Run the commands you need from the repository root. Replace the package path with your own file. The dot refers to the current project. You can use a different directory instead.

```sh
# Check an app version and resource sizes
python -m salab package "demo.apk"

# Find entry points and tests, then map the repository
python -m salab takeover .
python -m salab architecture .

# List definitions or trace callers of one function
python -m salab semantic .
python -m salab semantic . --focus salab.inventory.scan

# Save the project overview
python -m salab report . -o report.md
```

[Supported packages](docs/packages.md#english-quick-start) include APK, AAR, APKS and XAPK for Android, IPA for iOS, and EXE, MSIX and APPX for Windows. Available details vary by format and platform.

Python source analysis works out of the box. [JavaScript and TypeScript require additional setup](docs/automatic-analysis.md#english-quick-start). The analyzer does not run the application and can miss calls determined at runtime.

[Compare public pages](docs/automatic-analysis.md#english-quick-start) · [Add evidence](docs/cli.md#add-evidence) · [Customize AI prompts](docs/cli.md#compose-a-task-prompt)

</details>

<details>
<summary><strong>Update local Skills and project source</strong></summary>

GitHub Actions checks upstreams weekly. To update your own copy, run these commands in the checkout.

```sh
python -m salab skill list       # Browse guides and tool references offline
python -m salab update           # Preview changes on GitHub
python -m salab update --apply   # Install the analysis Skill or sync your selections
python -m salab update --status  # Verify installed versions offline
```

The [on-demand library](docs/cli.md#on-demand-guides) supports one-time downloads. Interactive comparisons and package reports offer missing guides and default to skipping them. Comparison prompts include consent instructions for the assistant.

To update the checkout too, run `python -m salab update --project --apply` on a clean `main`. See [local updates](docs/cli.md#local-updates) for optional sources, prompt usage and rollback.

</details>

> **Moved** — Project handoff guides, team collaboration practices and maintenance templates moved to **[Vibe Coding Standards](https://github.com/AmberHan/vibe-coding-standards)**. [Find files by their former paths](docs/maintenance.md).

[Before sharing](docs/compliance-and-safety.en.md) · [Module guide](docs/modules.md) · [Design notes](docs/analysis-sources.md) · [Roadmap](ROADMAP.md) · [Contributing and maintenance](CONTRIBUTING.md#maintenance-workflow) · [Changelog](CHANGELOG.md) · [Report a concern](SECURITY.md) · [MIT license](LICENSE)
