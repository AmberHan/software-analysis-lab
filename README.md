# Software Analysis Lab

**English** · [简体中文](README.zh-CN.md)　|　[Quick start](#quick-start) · [CLI guide](docs/cli.md) · [Documentation](docs/README.md)

**Software Analysis Lab is a local toolkit for product and engineering teams.** Compare products, explore source code and link recommendations to the original claims, app versions and lines of code.

## What the project is for

Suppose your team is deciding **whether to build an offline mode**. A product manager has three product guides. An engineer has the team's codebase. Each can investigate a different part of the same decision.

| Question | How to investigate | What to share |
| --- | --- | --- |
| Competitive analysis · Who claims to support offline use? | Compare help pages, check app versions and flag contradictions. | A feature matrix with citations and claims to test. |
| Code analysis · What might change? | Pick a relevant function in source you can review. Trace its callers and possible tests. | An impact report with files and line numbers. |
| Product decisions · What deserves investment? | Weigh user needs and implementation costs against observations, inferences and open questions. | A recommendation with supporting evidence and a specific user task to test next. |

Start with any question. The CLI organizes evidence and the team sets priorities. See the [module guide](docs/modules.md) for command details and the [roadmap](ROADMAP.md) for planned improvements.

## What can I do with it?

| What you have | What you get |
| --- | --- |
| **Product descriptions, help articles or public web pages** | A [feature comparison](docs/automatic-analysis.md#english-quick-start) showing what vendors say they support, what’s planned and where sources disagree. Follow each finding back to the source. |
| **An Android, iOS or Windows app package** | An [app summary](docs/packages.md#english-quick-start) with available details such as name, version, system requirements and file size. Some formats also show how much space media takes up. No installation required. |
| **An unfamiliar open-source project** | A [reading list](docs/cli.md) with likely starting points, key directories and existing tests so you can decide which files to open first. |
| **A function you’re about to change** | An [impact report](docs/automatic-analysis.md#english-quick-start) showing which modules and tests may depend on that function, down to the file and line. |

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

## How can I use the results?

**Decide which gaps matter.** Group different names for the same feature, then use the [decision template](templates/en/case-report.md) to explain who benefits, what it might cost and how to judge the result. “Not found” means the documents didn’t answer the question. Check the product itself before ruling a feature out.

**Show teammates how you reached a conclusion.** Separate what you tested, what you inferred and what you still need to check. [Share the report and evidence together](docs/cli.md#offline-handoffs) so others can review them offline and confirm the files arrived intact.

**Keep up with projects you use.** This repository checks [selected open-source projects](registry/upstreams.tsv) weekly. Maintainers review changes before updating analysis methods or prompts.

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

Find E015 in the matrix. The sample keeps the original Chinese label “离线使用” for offline use. Atlas has no mention, Birch claims support and Cedar contradicts itself. The evidence log shows both passages. A useful next test is to save a session, disconnect and try to open it again in each app.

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
python -m salab update           # Preview changes on GitHub
python -m salab update --apply   # Install the analysis Skill or sync your selections
python -m salab update --status  # Verify installed versions offline
```

To update the checkout too, run `python -m salab update --project --apply` on a clean `main`. See [local updates](docs/cli.md#local-updates) for optional sources, prompt usage and rollback.

</details>

> **Moved** — Project handoff guides, team collaboration practices and maintenance templates moved to **[Vibe Coding Standards](https://github.com/AmberHan/vibe-coding-standards)**. [Find files by their former paths](docs/maintenance.md).

[Before sharing](docs/compliance-and-safety.en.md) · [Module guide](docs/modules.md) · [Design notes](docs/analysis-sources.md) · [Roadmap](ROADMAP.md) · [Contributing and maintenance](CONTRIBUTING.md#maintenance-workflow) · [Changelog](CHANGELOG.md) · [Report a concern](SECURITY.md) · [MIT license](LICENSE)
