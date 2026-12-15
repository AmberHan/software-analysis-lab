# Software Analysis Lab

**English** · [简体中文](README.zh-CN.md)　|　[Sample report](examples/upstream/report.md) · [CLI guide](docs/cli.md) · [More examples](cases/README.md)

**New to a repository? Find the first few files worth opening.**

`salab` is an offline Python command-line tool. Point it at a local project to get a Markdown checklist of likely entry points, tests and automated jobs. Turn your notes into a report that tells the next person what you found, how you know and what still needs checking.

![An early handoff showing salab/\_\_main\_\_.py as a possible entry point and a reminder to check the test command.](assets/demo.svg)

## Try it on this repository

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

- **Hand off your project.** Use the [first-week guide](playbooks/project-takeover/README.en.md) to document startup steps and known issues. Send the report and notes together as an [offline bundle](docs/cli.md#offline-handoffs).
- **Work on a bug with AI.** Run `python -m salab prompt build . --task fix` to preview a [project-specific prompt](docs/cli.md#compose-a-task-prompt). The command sends nothing to a model.
- **Compare product behavior.** Try [Which rows get exported?](cases/filtered-export.md) Use three rows of data to decide what you can conclude from a CSV file. No installation required.

Check paths and notes for private information before sharing reports or prompts. Follow the [responsible use guide](docs/compliance-and-safety.en.md).

## Contribute

Add a small example, improve a translation or teach the scanner to recognize a test file it missed. Pick a [starter task](ROADMAP.md), [find the relevant module](docs/modules.md#english-guide-for-contributors) and follow the [contribution guide](CONTRIBUTING.md).

[Choose a task](docs/tasks.md) · [Documentation](docs/README.md) · [Changelog](CHANGELOG.md) · [Report a concern](SECURITY.md) · [MIT license](LICENSE)
