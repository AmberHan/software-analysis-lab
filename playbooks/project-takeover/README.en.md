# Taking over a project

[简体中文](README.md) · [Worked example](../../cases/repo-handoff.md) · [Handoff report](templates/takeover-report.en.md)

Start with a reproducible baseline. Keep failed and skipped commands in the report. Link each finding to a file, commit or actual run. Keep secrets and private logs out of prompts.

## Day one · Map the project

[中文](prompts/01-takeover-scan.md)

```text
Read this repository without editing files or running project code.
Cite the files that define entry points, build, start, test and deployment.
Map modules, dependencies, data stores and scheduled work. Trace up to three
core journeys and say where a maintainer would look if each failed.
List baseline commands, expected results, missing prerequisites and questions
for the previous owner. Label unverified claims and give a way to check each.
```

Record the branch, revision and environment. Review commands before running them in a suitable environment. Capture timings and known failures.

## Week one · Make a small change

Use the [change review](../../templates/change-review.md) to identify one assumption you can test. Capture the check using the [verification template](../../templates/verify-skill.md) or follow the [salab example](../../examples/verify-salab/SKILL.md).

[中文](prompts/02-health-check.md)

```text
Using the repository history and baseline results I provide, rank recurring
failures and frequently changed modules by impact and test coverage.
Consider build reliability, dependencies, coupling, compatibility, monitoring,
release and rollback. For each priority give evidence, a minimal fix, a test
and a recovery plan. Flag changes that need characterization tests first.
```

Choose a real, reversible task. Reproduce the issue, make one focused change, run checks and ask for review. Record which other modules must be checked together.

## Month one · Measure improvements

[中文](prompts/03-optimization-plan.md)

```text
Target workflow: [...]
Baseline metric and environment: [...]
Propose an experiment without editing code. Compare options by expected
benefit, cost and maintenance burden. Change one variable, specify a control,
success threshold, compatibility checks and rollback. If the baseline is
missing, give a measurement plan before recommending an optimization.
```

Document releases, alerts, recovery and ownership. Use the next 60 days to close the highest-impact gaps. Keep refactoring and changes in behavior in separate commits.
