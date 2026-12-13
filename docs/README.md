# 资料索引 · Library

[English home](../README.md) · [中文首页](../README.zh-CN.md) · [案例 / Examples](../cases/README.md)

## 核心工作流 · Core workflows

[按任务选择入口 / Choose a task](tasks.md) · [改前三问 / Change review](../templates/change-review.md) · [验证模板 / Verification template](../templates/verify-skill.md) · [试用结果 / Pilot results](dstack-pilot.md)

| Topic / 主题 | English | 简体中文 |
| --- | --- | --- |
| CLI | [Command guide](cli.md) · [Real case](../examples/upstream/README.md) | [命令行指南](cli.zh-CN.md) · [修复实录](../examples/upstream/README.zh-CN.md) |
| Product analysis | [Seven prompts](../prompts/README.en.md) · [Report](../templates/en/case-report.md) | [分步提示词](../prompts/README.md) · [报告](../templates/case-report.md) |
| Project takeover | [Guide](../playbooks/project-takeover/README.en.md) · [Report](../playbooks/project-takeover/templates/takeover-report.en.md) | [接手指南](../playbooks/project-takeover/README.md) · [报告](../playbooks/project-takeover/templates/takeover-report.md) |
| Evidence | [Log](../templates/en/evidence-log.md) · [Responsible use](compliance-and-safety.en.md) | [证据日志](../templates/evidence-log.md) · [合规边界](compliance-and-safety.md) |

## 团队工程 · Team engineering

[English field guide](engineering.en.md) · [Task specification](../templates/en/task-spec.md) · [Architecture map](../templates/en/architecture-map.md) · [Project rules](../templates/en/global-agent-rules.md) · [Merge review](../templates/en/merge-gate.md)

The original articles and registry notes below are in Chinese. The English field guide covers the team workflow, maintenance, extension evaluation and upstream checks.

| 主题 | 资料 |
| --- | --- |
| 团队协作 / Team practices | [七步工作流](team-ai-workflow.md) · [多 Agent 协作](multi-agent-operations.md) · [维护规范](maintenance-standards.md) |
| 工程模板 / Engineering templates | [任务规格](../templates/task-spec.md) · [架构地图](../templates/architecture-map.md) · [全局规则](../templates/global-agent-rules.md) · [合并前安检](../templates/merge-gate.md) · [验证脚本模板](../templates/verify.sh) |
| 扩展评估 / Extensions | [扩展选型](extension-selection.md) · [Skill 评估](skill-evaluation.md) · [候选](../registry/candidates.md) · [已采用](../registry/adopted.md) |
| 上游维护 / Upstream tracking | [同步策略](upstream-sync.md) · [上游登记表](../registry/upstreams.tsv) · [检查脚本](../tools/check-upstreams.sh) · [2026-12-14 资讯补充](supplement-2026-12-14.md) · [dstack 研究简报](research-dstack-2026-12-14.md) |

`templates/verify.sh` 供其他项目按需改编。本仓库的离线检查用 `python tools/check_repo.py`。

Use `python tools/check_repo.py` for this repository. The [verification template](../templates/verify.sh) is for adapting to other projects.
