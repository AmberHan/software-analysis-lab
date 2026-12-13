# 按任务选择入口 · Start with your task

[资料索引 / Library](README.md) · [试用记录 / Pilot](dstack-pilot.md)

按本次要交付的结果选一行。只在需要时查其他材料。跨任务的工作分别记录验收结果。

Choose the row for the outcome you need. If a project spans multiple tasks, verify each outcome separately.

| 任务 / Task | 中文入口 | English entry | 原则与最小证据 / Minimum evidence |
| --- | --- | --- | --- |
| 竞品分析 / Product comparison | [分析提示词](../prompts/README.md) | [Analysis prompts](../prompts/README.en.md) | 先定授权范围，再给结论标来源和等级。 / Agree on scope, then cite and grade each claim. |
| 项目接手 / Handoff | [接手指南](../playbooks/project-takeover/README.md) | [Handoff guide](../playbooks/project-takeover/README.en.md) | 记录版本、实际基线和未运行项。 / Record the revision, actual baseline and skipped steps. |
| 修复缺陷 / Bug fix | [改前三问](../templates/change-review.md) | [Change review](../templates/change-review.md) | 同一输入下的失败、修复后结果和回归测试。 / Keep the failing input, corrected behavior and regression test. |
| 重构 / Refactor | [任务规格](../templates/task-spec.md) | [Task specification](../templates/en/task-spec.md) | 先写保持不变的行为，再比较改动前后的输出和副作用。 / Define invariants, then replay the baseline and compare outputs and side effects. |
| 安全审计 / Safety review | [授权与材料边界](compliance-and-safety.md) | [Responsible use](compliance-and-safety.en.md) | 确认授权范围，公开材料只保留脱敏影响和修复状态。 / Document authorization, sanitized impact and remediation status. |

[中文提示词索引](../prompts/README.md)涵盖 00–08，其中 07 和 08 是独立复核任务。验证可参考[本仓试用样例](../examples/verify-salab/SKILL.md)。

Use the [verification example](../examples/verify-salab/SKILL.md) for a repeatable check. For a project-specific guide, start with the [skill template](../templates/verify-skill.md).
