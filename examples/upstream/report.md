# Project report

Path inventory only. No source inspected or tests run.

**A · Files observed**

69 files · 3 test candidates · 2 workflow files

| Top level | Files |
| --- | --- |
| . | 6 |
| .github | 5 |
| cases | 5 |
| docs | 10 |
| playbooks | 7 |
| prompts | 11 |
| registry | 3 |
| salab | 4 |
| skills | 2 |
| templates | 9 |
| tests | 3 |
| tools | 4 |

| Source suffix | Files |
| --- | --- |
| .py | 8 |
| .sh | 4 |

| Manifest | Tool hint |
| --- | --- |
| pyproject.toml | Python |

## Possible entry points

- salab/\_\_main\_\_.py

## Test candidates

- tests/test\_checks.py
- tests/test\_cli.py
- tests/test\_upstreams.sh

## GitHub workflows

- .github/workflows/upstream-check.yml
- .github/workflows/validate.yml

## Evidence supplied by the reviewer

| id | grade | claim | source | next\_check |
| --- | --- | --- | --- | --- |
| E01 | A | The previous workflow returned success when issue creation failed in the offline simulation. | 26468f4, upstream-check.yml, simulated gh exit 4 | Compare with E02 |
| E02 | A | The new notifier propagates exit 4 on creation failure and exit 3 on list failure. | tests/test\_upstreams.sh, create-error and list-error | Repeat offline regression test |
| E03 | A | A mixed run creates one notification and exits 2 in the simulation. | tests/test\_upstreams.sh, mixed | Repeat offline regression test |
| E04 | B | Weekly update failures should now be visible to maintainers who review failed jobs. | E02, E03 and the workflow run step | Review a scheduled run |
| E05 | C | The hosted job can create an issue in this repository. | Offline doubles do not exercise hosted permissions | Check the next legitimate update and its issue link |

## C · Verify before changing code

- [ ] Confirm the launch path against the README.
- [ ] Review the test command and record a baseline.
- [ ] Record a rollback trigger and recovery steps.
