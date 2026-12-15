# Code analysis map

[简体中文](../architecture-map.md) · [CLI guide](../../docs/cli.md) · [Evidence log](evidence-log.md)

Start with a question you can test. Use `python -m salab architecture .` to locate candidate modules, then check the code, tests and actual output. Directory names are only clues.

## Scope

- Product, version, environment and authorized scope
- User action and expected outcome
- Behavior outside this investigation

## Modules and evidence

| Module | Responsibility | Entry point | Inputs | Outputs | Stored changes | Evidence ID |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

## Trace one user journey

1. Follow the action to its entry point. Record the call order and external dependencies.
2. Compare a normal input with a counterexample. Record outputs, failure handling and visible state changes.
3. Separate observations, inferences and open questions. Give each unverified claim a check that could disprove it.

For example, a two-row export confirms the file contents. To learn where filtering happened, trace the call path or inspect a relevant test. [Try the exercise](../../cases/filtered-export.md).

## Decision

- What behavior is worth adopting? Which conditions does it depend on and when could it fail?
- What evidence could change the decision? Record the outcome and acceptance criteria in the [decision report](case-report.md).
