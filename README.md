# Software Analysis Lab

**English** · [简体中文](README.zh-CN.md)　|　[Sample report](examples/upstream/report.md) · [CLI guide](docs/cli.md) · [More examples](cases/README.md)

**How does another product work? What can the code confirm? What should we build?**

Software Analysis Lab connects product comparisons, code analysis and product decisions. Work from the examples and templates alone, or use the offline `salab` CLI to find files worth reading and record the evidence behind a decision.

| Question | Start here | Outcome |
| --- | --- | --- |
| **Product comparison** · When can users complete this task? | [Seven prompts](prompts/README.en.md) · [Analysis skill](skills/competitor-software-analysis/SKILL.md) | A feature comparison with sources |
| **Code analysis** · Where should I look for the behavior? | [Map the repository](docs/cli.md) · [Worked investigation](examples/upstream/README.md) | Likely entry points, tests and findings you can verify |
| **Product decisions** · Is the idea worth building? | [CSV exercise](cases/filtered-export.md) · [Decision template](templates/en/case-report.md) | Trade-offs, risks and acceptance criteria |

> **Moved** — Project handoff guides, AI coding practices, review and rollback templates now live in [Vibe Coding Standards](https://github.com/AmberHan/vibe-coding-standards). [Find a moved file](docs/maintenance.md). Analysis commands such as `salab takeover` stay here.

## One question, two exports

A filter reduces three tasks to two. How many rows should **Export CSV** write? In the [exercise](cases/filtered-export.md), the first export contains two rows. Clearing the filter brings back the third. The label leaves room for confusion, and the files alone cannot tell us whether the server applied the filter.

Our proposal is to label the actions “Export 2 filtered rows” and “Export all 3 rows”. Check the actual IDs in each file and test pagination separately. You can work through the exercise in your browser.

## Find the code worth reading

![An early handoff showing salab/\_\_main\_\_.py as a possible entry point and a reminder to check the test command.](assets/demo.svg)

You'll need Git and Python 3.10 or later. After cloning, you can work offline without installing packages or signing up for an AI service.

```sh
git clone https://github.com/AmberHan/software-analysis-lab.git
cd software-analysis-lab
python -m salab takeover .
```

The dot means the current directory. The checklist prints to your terminal. The scanner uses file names and directory structure alone. It never reads source code, starts the application or runs tests.

**Trying your own project?** Stay in `software-analysis-lab` and replace the dot with your project's path. If `my-app` sits next to this repository, this command saves its checklist as `handoff.md` in your current directory.

```sh
python -m salab takeover "../my-app" -o handoff.md
```

## The job passed. Where was the notification?

Every week, this repository checks for updates to the projects we follow. When it finds one, it opens a GitHub issue to notify maintainers. We discovered that the job could report success even when it failed to open the issue.

If you picked up that bug today, two files in your checklist would give you a starting point.

1. Under **GitHub workflows**, open [upstream-check.yml](.github/workflows/upstream-check.yml). The `run` line points to [notify-upstreams.sh](tools/notify-upstreams.sh), the script that sends the notification.
2. Under **Test candidates**, open [test_upstreams.sh](tests/test_upstreams.sh) and search for `create-error`. That test simulates a failure to create an issue.

Does the fix guarantee the next notification will arrive? Here's how we answered that question in the [write-up](examples/upstream/README.md).

| Confidence | What we could say |
| --- | --- |
| **A · Confirmed** | In the same simulation, the old workflow reported success. The new script returned the expected error code 4. |
| **B · Inferred** | Maintainers who review failed jobs should now have an easier time spotting a missed notification. |
| **C · Open question** | Can the live job create issues? Check the run log and issue link the next time an update arrives. |

### Generate the report

From the repository root, run the command below with the [five sample observations](examples/upstream/evidence.tsv). Open `review.md` and compare it with the [original report](examples/upstream/report.md). File counts may differ as the repository changes.

```sh
python -m salab report . --evidence examples/upstream/evidence.tsv -o review.md
```

You write the claims and assign the grades. `salab` checks the table format and requires a next step for every grade C claim. It preserves existing files, so choose a fresh output name for each run.

## Where to go next

- **Share your findings.** Send your report and evidence together in an [offline bundle](docs/cli.md#offline-handoffs).
- **Compare products with AI.** Run `python -m salab prompt build . --task compare` to preview a [comparison prompt](docs/cli.md#compose-a-task-prompt). Nothing is sent to a model.

Check paths and notes for private information before sharing reports or prompts. Follow the [responsible use guide](docs/compliance-and-safety.en.md).

## Contribute

We follow [Vibe Coding Standards](https://github.com/AmberHan/vibe-coding-standards). Identify the behavior to preserve, replay the same input and describe how to roll back. See [our maintenance workflow](CONTRIBUTING.md#maintenance-workflow) for the checks we run here.

Add a small example, improve a translation or teach the scanner to recognize a test file it missed. Pick a [starter task](ROADMAP.md), [find the relevant module](docs/modules.md#english-guide-for-contributors) and follow the [contribution guide](CONTRIBUTING.md).

[Choose a task](docs/tasks.md) · [Documentation](docs/README.md) · [Changelog](CHANGELOG.md) · [Report a concern](SECURITY.md) · [MIT license](LICENSE)
