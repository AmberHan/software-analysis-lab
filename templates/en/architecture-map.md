# Architecture map — [project]

[简体中文](../architecture-map.md) · [Handoff guide](../../playbooks/project-takeover/README.en.md)

Start with `salab architecture .`. Confirm each inferred responsibility with a source reference or a maintainer.

## Purpose and operating environment

Who uses the system, what does it do and where is it deployed?

## Boundaries

| Module | Responsibility | Entry point | Inputs | Outputs | Stored state | Evidence |
| --- | --- | --- | --- | --- | --- | --- |

## Key journey

- Trigger and user-visible outcome
- Modules involved and order of execution
- Where state changes and what happens on failure
- How to reproduce a normal run and a recovery

## Dependencies

| Service | Purpose | Interface | Configuration location | Impact of failure |
| --- | --- | --- | --- | --- |

## Maintenance risks

- Frequently changed areas and test gaps
- Compatibility commitments and surprising constraints
- Coupled changes to verify together
- Open questions and owners
