# salab command guide

[简体中文](cli.zh-CN.md) · [Home](../README.md) · [Worked report](../examples/upstream/report.md)

See [automated analysis](automatic-analysis.md) for `semantic` and `compare`. Both support `--json`. Only `compare --online` requests explicit web pages.

## Run from a checkout

Run `python -m salab package "demo.apk"` to read local app metadata without starting the app. See [package inventory](packages.md) for the eight supported formats and export options.

Use Python 3.10 or later. Run from this project's root. No package installation, network connection, AI account or external service is needed for these commands.

```sh
python -m salab --version
python -m salab takeover .
python -m salab architecture .
python -m salab report . --lang en --evidence examples/upstream/evidence.tsv
```

For another repository, replace the dot with its path. Quote paths with spaces. The scanner never runs the target's project code.

## Install the command

In a virtual environment, run `python -m pip install .` from this checkout. Pip may download build dependencies. After installation, run `salab --version` from another directory. The installed command has no third-party runtime dependencies. Uninstall with `python -m pip uninstall software-analysis-lab`.

| Command | Result |
| --- | --- |
| `salab init` | Create a blank `.salab/evidence.tsv`. An optional directory replaces `.salab`. |
| `salab takeover .` | Candidate entry points, tests, workflows and first-change checklist |
| `salab architecture .` | Top-level file counts, source extensions, manifests and likely entry paths |
| `salab report .` | The combined map and checklist, optionally with a reviewer’s log |

All scan commands accept `--lang en` (default), `--lang zh` and `--out NEW.md`. Standard output is the default. File output uses UTF-8 and refuses to overwrite an existing file. The parent directory must exist.

## Add evidence

Run `salab init`, edit the TSV with a text editor and pass it explicitly with `salab report . --evidence .salab/evidence.tsv --out .salab/report.md`. See the [example log](../examples/upstream/evidence.tsv). Preserve five tab-separated fields per row.

| Field | Meaning |
| --- | --- |
| id | Unique letters, numbers, hyphens or underscores in ASCII |
| grade | A for observed, B for supported inference, C for unverified |
| claim | One reviewable statement |
| source | Sanitized reference or observation |
| next_check | Required for C. For A or B keep the final tab even if the value is empty. |

For the [filtered export](../cases/filtered-export.md), use “The first export contained only IDs 11 and 13” for `claim`, “E01 and E02, first export only, pagination untested” for `source`, and “Compare all IDs after filtering across pages” for `next_check`. Grade only the observed result A.

The CLI validates structure and prints your labels. Review the substance yourself. Language selection affects headings and prompts, leaving supplied evidence unchanged.

## Offline handoffs

Create a new directory with `--bundle`. The recipient needs only the directory and a version of salab with `verify`. Try the public example from the checkout.

```sh
python -m salab report . --evidence examples/upstream/evidence.tsv --bundle .handoff
python -m salab verify .handoff
```

The directory contains `report.md` and `manifest.json`. Only an explicit `--evidence` adds `evidence.tsv`. It uses the same validated five fields as the report and may normalize whitespace and quoting. The exporter collects no source code or local configuration. Inspect paths and evidence for private details before sharing. Transfer the whole `.handoff` directory. Some file managers hide folders whose names start with a dot.

Schema 1 records the salab version, report language, byte counts and SHA-256 hashes. Export prints the manifest's own SHA-256. If you get that digest through a separate trusted channel, run `python -m salab verify .handoff --sha256 EXPECTED_64_HEX_DIGITS`. Ordinary verification cannot detect replacement of both the files and their manifest or establish the truth of claims.

Success returns 0. Missing, additional or linked files, checksum failures and malformed evidence return 2. Keep the last verified copy and request a fresh export if verification fails. The parent must exist and the destination must be new. Use `-o` alone for a single Markdown file.

## Compose a task prompt

Run `python -m salab prompt build . --task fix` to preview Markdown. Choose `takeover` (default), `compare`, `fix`, `refactor` or `review` (permissions and redaction). Manifest hints, test candidates and workflows determine the checks. Scope and A/B/C evidence requirements stay in every prompt. The command runs no target code and contacts no model.

Review `examples/python-handoff.json` and choose a fresh local profile for this example. Run from the checkout.

```sh
python -m salab prompt enable examples/python-handoff.json --profile .salab/prompts.json
python -m salab prompt status . --profile .salab/prompts.json
python -m salab prompt build . --profile .salab/prompts.json
python -m salab prompt disable python-handoff --profile .salab/prompts.json
python -m salab prompt rollback --profile .salab/prompts.json
```

`status` shows built-ins, extension versions, matches, skip reasons, extension digest and rollback availability. The last command restores the disabled plugin. One previous snapshot is kept. Enabling identical content preserves it. Omit `--profile` to use built-ins alone. Keep profiles in a trusted directory and use one writer at a time.

Copy the example to create a text extension. Use an `id` starting with a lowercase letter and a three-part numeric `version`. The task must match an entry in `tasks`. An empty `tools` array matches any project, otherwise at least one [tool label](../salab/inventory.py) must match. Supply 1–4096 characters each in `en` and `zh`. Enabling stores a copy. Enable the same ID again to update. The SHA-256 digest helps detect accidental changes. Review the text before trusting it.

## Limits

The map uses file names and extensions. A candidate entry, framework hint or test path needs confirmation. Path inventory commands do not infer call graphs or test results. It shows up to ten paths per candidate list. It counts working-tree files, including untracked files, without consulting Git ignore rules. It skips hidden entries except `.github`, linked descendants, and [common output, dependency and sample directories](../salab/inventory.py). File and directory names may still be private. Inspect reports before sharing.
