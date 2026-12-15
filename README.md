# Software Analysis Lab

**English** · [简体中文](README.zh-CN.md)　|　[CLI guide](docs/cli.md) · [Automated analysis](docs/automatic-analysis.md#english-quick-start) · [Documentation](docs/README.md)

**Compare product features, trace calls in source code and decide what to build next.**

Give `salab` two product descriptions to see where their features differ and which passages support each finding. Point it at a codebase to find definitions, call sites and modules a change could affect.

## Modules

| Feature | What you can do | What you get |
| --- | --- | --- |
| [Product comparison](docs/automatic-analysis.md#english-quick-start) | Compare your product with competitors, including planned features and missing information | Feature matrix, excerpts and open questions |
| [Repository mapping](docs/cli.md) | Locate entry points, configuration and tests in an unfamiliar project | Directory map and files to read first |
| [Package inventory](docs/packages.md) | Check Android, iOS or Windows releases with `salab package demo.apk` | Available release fields, architecture, file digest and archive totals |
| [Source analysis](docs/automatic-analysis.md#english-quick-start) | Identify direct and indirect callers before changing a function | Call paths, files and line numbers |
| [Evidence tracking](templates/en/evidence-log.md) | Separate test results, inferences and unknowns | Sources and follow-up checks for each claim |
| [Product decisions](templates/en/case-report.md) | Weigh user needs and engineering cost before adopting, adapting or deferring a feature | Priorities, rationale and acceptance criteria |
| [AI assistance](prompts/README.en.md) | Ask an assistant to map user journeys and find gaps in your research | Reusable prompts and review questions |
| [Reports and handoffs](docs/cli.md#offline-handoffs) | Share findings with a teammate who can check the files offline | Markdown report, evidence table and file manifest |

> **Moved** — Project handoff guides, team collaboration practices and maintenance templates moved to **[Vibe Coding Standards](https://github.com/AmberHan/vibe-coding-standards)**. [Find files by their former paths](docs/maintenance.md).

## How do competing photo apps group faces?

**What can users do when the same person appears in two albums?** Both apps advertise automatic face grouping. A feature list alone can hide a useful difference in how users correct mistakes.

Try the fictional help notes for [our app](examples/albums/ours.txt) and [a rival app](examples/albums/peer.txt). This comparison uses text alone. You can leave photos on your device.

```mermaid
flowchart LR
    A["Our help notes"] --> C["salab compare<br/>Match features"]
    B["Rival help notes"] --> C
    C --> D["Both apps<br/>Group faces and remove<br/>misplaced photos"]
    C --> E["Rival app only<br/>Select two groups → Merge"]
    E -.-> F["Still to test<br/>Can users undo a merge?"]
    classDef gap fill:#fff1d6,stroke:#b7791f,color:#713f12
    classDef action fill:#d9f5ec,stroke:#16866a,color:#134e4a
    class E gap
    class D action
```

**Run the comparison.** You need Git and Python 3.10+. If you already have the repository, run just the last line from its root.

```sh
git clone https://github.com/AmberHan/software-analysis-lab.git
cd software-analysis-lab
python -m salab compare Ours=examples/albums/ours.txt Rival=examples/albums/peer.txt
```

**Read the result.** Find “merging people” and look up `E005` and `E006` in the evidence table. Our app explicitly rules out merging. The rival describes how to do it. Neither document mentions undoing a merge. Test that separately.

**Use your own materials.** Put your product first, then add each competitor as `Name=path`. Use plain text, Markdown or HTML. Transcribe any relevant screenshot text first. Append `--feature "Merging people"` to focus on one feature or `-o comparison.md` to save the report.

## Where does a feature live in the code?

Run these commands from the repository root. The first lists definitions and calls. The second traces callers of `scan`, the function that inventories a directory.

```sh
python -m salab semantic .
python -m salab semantic . --focus salab.inventory.scan
```

One caller is `salab.prompt.compose`, which builds prompts. When you change the scanning rules, check whether the generated prompts change too.

Replace `.` with your source directory, then replace `salab.inventory.scan` with a qualified name from the first report. Python works out of the box. [JavaScript and TypeScript](docs/automatic-analysis.md#english-quick-start) require extra setup. Static analysis does not run the application and may miss dynamic calls.

## Turn a finding into a development task

Record your recommendation in the [decision template](templates/en/case-report.md). For the photo app, first find out how often people see duplicate albums. If you decide to build merging, check that every photo survives the merge and that users can restore both original groups.

[Analysis skill](skills/competitor-software-analysis/SKILL.md) · [Export a report with evidence](docs/cli.md#offline-handoffs) · [Before sharing](docs/compliance-and-safety.en.md)

---

We follow Vibe Coding Standards. See our [maintenance workflow](CONTRIBUTING.md#maintenance-workflow) for local checks and review criteria.

[Module guide](docs/modules.md) · [Design notes](docs/analysis-sources.md) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Report a concern](SECURITY.md) · [MIT license](LICENSE)
