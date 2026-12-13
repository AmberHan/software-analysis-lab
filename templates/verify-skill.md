# 项目验证 Skill 模板 · Project verification skill

[试用示例 / Worked example](../examples/verify-salab/SKILL.md) · [提案来源 / Research](../docs/research-dstack-2026-12-14.md)

将下面的骨架复制到候选目录 `verify-项目名/SKILL.md`。替换占位符，先在干净环境自行运行，通过后再考虑正式启用。现有的[单次检查脚本模板](verify.sh)可以作为其中一步。

Copy the outline into a candidate skill directory. Match the name to the directory, replace the placeholders and run it once in a clean environment. The [one-shot check template](verify.sh) can cover a single step.

```markdown
---
name: verify-project
description: Verify [project and user-visible outcome] after [specific change].
---

# Verify [project]

## 启动与预检 / Start and check prerequisites

- Working directory, revision, runtime versions and allowed environment
- Setup and health check commands with expected output
- When to stop, which failures to report and how to avoid production data

## 用户路径 / User journeys

| Goal | Input | Command or steps | Result to check | Evidence |
| --- | --- | --- | --- | --- |
| [first use] | | | | |
| [core task] | | | | |
| [failure or recovery] | | | | |

## 证据 / Evidence

- Record the command, environment, observed output, exit status and artifact location.
- State the fact each result proves. Label incomplete or skipped checks explicitly.
- Include one negative case that would fail if a critical assumption were false.

## 清理 / Cleanup

- Close only processes started by this run. Remove only disposable fixtures.
- Keep each run's evidence separate. Never overwrite or discard prior evidence.
- Document what remains, any redactions and the expected state after cleanup.
```

**试跑验收 / Trial acceptance** — 选 3 至 5 条用户路径，至少一条跑通并保留可复核证据。第一次试跑失败时记录阻塞点，暂停推广。 / Select 3–5 journeys. Complete at least one and retain reviewable evidence. Record blockers before wider adoption.
