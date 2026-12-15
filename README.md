# Software Analysis Lab

**English** · [简体中文](README.zh-CN.md)　|　[CLI guide](docs/cli.md) · [Package inventory](docs/packages.md#english-quick-start) · [Documentation](docs/README.md)

**An open-source toolkit for comparing products, checking app versions, tracing code and deciding which features to adopt.**

Start with product documents to compare features, an app package to check a particular release, or a source directory to trace an implementation. Each workflow works independently.

## Modules

### Product research and decisions

| Capability | What you can do | How |
| --- | --- | --- |
| **Product comparison** | Compare claims in documents or specified public pages. Distinguish support, lack of support, plans, mentions, missing information and conflicting claims. | [Automated comparison](docs/automatic-analysis.md#english-quick-start) |
| **Feature aliases** | Group aliases under a feature you choose and combine multiple sources for a single product. | [Define features](docs/automatic-analysis.md#english-quick-start) |
| **Source tracing** | Follow evidence IDs to matching passages and locations. When a description is missing, see which sources were checked. | [Review evidence](docs/cli.md#add-evidence) |
| **User journey analysis** | Use screenshot notes and observations to compare entry points, steps, prerequisites, plan limits and failure states. | [AI-assisted inventory](skills/competitor-software-analysis/SKILL.md) |
| **Feature prioritization** | Get suggested follow-up checks for feature gaps. Weigh demand, cost and risk to set priorities and acceptance criteria. | [Decision template](templates/en/case-report.md) |

### Source code, architecture and change impact

| Capability | What you can do | How |
| --- | --- | --- |
| **Entry points** | Locate likely entry points, configuration files, tests and automated workflows. | [Inventory](docs/cli.md) · `takeover` |
| **Project structure** | See top-level directory counts, source types, build manifests and tooling clues. | [Repository map](docs/cli.md) · `architecture` |
| **Definitions and calls** | Locate functions, classes, methods, imports and call sites by file and line. | [Source analysis](docs/automatic-analysis.md#english-quick-start) · `semantic` |
| **Key functions** | Rank definitions by number of callers. Inspect parameters and counts of branches, loops, returns and exceptions. | [Code structure](docs/automatic-analysis.md#english-quick-start) |
| **Change impact** | Trace direct and indirect callers back to entry points and tests. See how many calls remain unresolved. | [Impact analysis](docs/automatic-analysis.md#english-quick-start) · `--focus` |

`takeover` and `architecture` inspect paths only. `semantic` reads Python source and optionally [JavaScript and TypeScript](docs/automatic-analysis.md#english-quick-start). Static analysis does not run the project and can miss dynamic calls.

### App package analysis

Inspect a [local package](docs/packages.md#english-quick-start) without installing or launching the app. Available fields depend on the package format and host platform.

| Platform | Formats | Available information |
| --- | --- | --- |
| Android | APK, AAR, APKS, XAPK | Package ID, version, build, SDK requirements, native architectures or split package details |
| iOS | IPA | App name, bundle ID, version, build and minimum OS version |
| Windows | EXE, MSIX, APPX | CPU architecture, product name, version and publisher where available |

All formats include file size and SHA-256. Archives also provide counts and sizes by category, such as media, resources and program files. Check product documentation or test the app to confirm whether users can access a feature.

### AI assistance, reports and collaboration

| Capability | What you can do |
| --- | --- |
| [Generate AI prompts](docs/cli.md#compose-a-task-prompt) | Build prompts for handoffs, product comparisons, fixes, refactors and material reviews. Inspect, enable, disable and roll back custom prompt extensions. |
| [Review conclusions](prompts/README.en.md) | Use guided prompts to spot omissions, overclaims and missing evidence. Mark findings as confirmed, inferred or unverified. |
| [Generate reports](docs/cli.md#add-evidence) | Start an evidence table with `init` and combine it with a project map using `report`. Product, source and package analyses also export JSON. |
| [Share and verify offline](docs/cli.md#offline-handoffs) | Package reports, optional evidence and a manifest with `--bundle`. Check file integrity and evidence format with `verify`. |
| [Track upstream changes](docs/upstream-sync.md) | The weekly workflow checks registered upstream projects and alerts maintainers to changes for review. It also supports manual runs. |

> **Moved** — Project handoff guides, team collaboration practices and maintenance templates moved to **[Vibe Coding Standards](https://github.com/AmberHan/vibe-coding-standards)**. [Find files by their former paths](docs/maintenance.md).

## Quick start

**Work with an AI assistant.** Give an assistant that can read this repository the [product analysis skill](skills/competitor-software-analysis/SKILL.md), authorized and sanitized material, and the decision you need to make. You can also copy the [step-by-step prompts](prompts/README.en.md). Local commands never call a language model.

**Run locally.** Use Git and Python 3.10+. Once cloned, the following commands work offline without a model account.

```sh
git clone https://github.com/AmberHan/software-analysis-lab.git
cd software-analysis-lab
python -m salab --help
```

Choose a command below. Replace `.` with your own project directory when needed.

```sh
# Compare product documents using the first product as the baseline
python -m salab compare Atlas=examples/compare/atlas.md Birch=examples/compare/birch.md

# Locate entry points and test candidates
python -m salab takeover .

# Find callers of a particular function
python -m salab semantic . --focus salab.inventory.scan
```

For your own comparison, supply `Name=path` for each plain text, Markdown or HTML document. Transcribe screenshots first. To inspect an app package, run `python -m salab package "path-to-file"`. Results print to the terminal. Append `-o result.md` to save a new file.

[Commands and options](docs/cli.md) · [Web sources and code analysis](docs/automatic-analysis.md#english-quick-start) · [Before sharing](docs/compliance-and-safety.en.md)

---

We follow Vibe Coding Standards. See our [maintenance workflow](CONTRIBUTING.md#maintenance-workflow) for local checks and review criteria.

[Module guide](docs/modules.md) · [Design notes](docs/analysis-sources.md) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Report a concern](SECURITY.md) · [MIT license](LICENSE)
