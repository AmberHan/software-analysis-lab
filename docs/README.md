# 文档索引 · Documentation

[中文首页](../README.zh-CN.md) · [English home](../README.md) · [模块导读 / How it works](modules.md) · [按任务选择 / Choose a task](tasks.md) · [案例与练习 / Examples](../cases/README.md)

## 第一次使用

想先看结果，可以直接打开[一份完整报告](../examples/upstream/report.zh-CN.md)。想自己跑一遍，从[命令行指南](cli.zh-CN.md)开始。

| 我想做什么 | 从这里开始 | 可以直接拿来用 |
| --- | --- | --- |
| 接手一个项目 | [第一周做哪些事](../playbooks/project-takeover/README.md) | [交接报告模板](../playbooks/project-takeover/templates/takeover-report.md) |
| 记录调查结果 | [怎么填写证据表](cli.zh-CN.md#加入证据) | [示例数据](../examples/upstream/evidence.zh-CN.tsv) · [手写记录模板](../templates/evidence-log.md) |
| 把报告交给同事 | [导出和校验交接包](cli.zh-CN.md#离线交接) | [分享前检查](compliance-and-safety.md) |
| 和 AI 一起工作 | [按任务生成提示词](cli.zh-CN.md#按任务组合提示词) | [项目维护 Skill](../skills/project-takeover-maintenance/SKILL.md) · [竞品分析 Skill](../skills/competitor-software-analysis/SKILL.md) |
| 对比产品功能 | [分步提示词](../prompts/README.md) | [决策报告模板](../templates/case-report.md) |

## Getting started

[Read a sample report](../examples/upstream/report.md) to see the result, or follow the [CLI guide](cli.md) to generate your own.

| Goal | Start here | Use this |
| --- | --- | --- |
| Take over a project | [Your first week](../playbooks/project-takeover/README.en.md) | [Handoff template](../playbooks/project-takeover/templates/takeover-report.en.md) |
| Document findings | [Add evidence](cli.md#add-evidence) | [Sample data](../examples/upstream/evidence.tsv) · [Markdown log](../templates/en/evidence-log.md) |
| Share a report | [Export and verify a bundle](cli.md#offline-handoffs) | [Sharing guidelines](compliance-and-safety.en.md) |
| Work with AI | [Compose a task prompt](cli.md#compose-a-task-prompt) | [Maintenance skill](../skills/project-takeover-maintenance/SKILL.md) · [Product analysis skill](../skills/competitor-software-analysis/SKILL.md) |
| Compare products | [Step-by-step prompts](../prompts/README.en.md) | [Decision report template](../templates/en/case-report.md) |

## 团队协作与维护 · For maintainers

改代码前，先用[改前三问](../templates/change-review.md)说明影响范围。需要让别人重复验证时，参考[试用记录](dstack-pilot.md)和[验证模板](../templates/verify-skill.md)。

Start with the [engineering guide](engineering.en.md) and [change review](../templates/change-review.md). English templates cover [task scope](../templates/en/task-spec.md), [architecture](../templates/en/architecture-map.md), [project rules](../templates/en/global-agent-rules.md) and [merge review](../templates/en/merge-gate.md). The reference notes below are in Chinese.

- **团队协作**　[七步工作流](team-ai-workflow.md) · [多 Agent 协作](multi-agent-operations.md) · [维护规范](maintenance-standards.md)
- **工程模板**　[任务规格](../templates/task-spec.md) · [架构地图](../templates/architecture-map.md) · [全局规则](../templates/global-agent-rules.md) · [合并前检查](../templates/merge-gate.md)
- **扩展评估**　[扩展选型](extension-selection.md) · [Skill 评估](skill-evaluation.md) · [候选清单](../registry/candidates.md) · [已采用清单](../registry/adopted.md)
- **上游维护**　[同步策略](upstream-sync.md) · [上游登记表](../registry/upstreams.tsv) · [检查脚本](../tools/check-upstreams.sh)
- **研究笔记**　[2026-12-14 资讯补充](supplement-2026-12-14.md) · [dstack 研究简报](research-dstack-2026-12-14.md)

在本仓库运行 `python tools/check_repo.py` 做离线检查。[Shell 脚本模板](../templates/verify.sh)供其他项目改编。

Run `python tools/check_repo.py` to check this repository offline. Adapt the [shell script template](../templates/verify.sh) for other projects.
