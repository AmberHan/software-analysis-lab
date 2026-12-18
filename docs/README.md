# 文档索引 · Documentation

[中文首页](../README.zh-CN.md) · [English home](../README.md) · [模块导读 / How it works](modules.md) · [按任务选择 / Choose a task](tasks.md) · [案例与练习 / Examples](../cases/README.md)

[自动分析与竞品对比 / Automated analysis](automatic-analysis.md) · [开源调研与取舍 / Design notes](analysis-sources.md)

## 从问题到决策

| 我想做什么 | 从这里开始 | 参考材料 |
| --- | --- | --- |
| 对比产品功能 | [七步分析提示词](../prompts/README.md) | [竞品分析 Skill](../skills/competitor-software-analysis/SKILL.md) |
| 找到相关代码与测试 | [命令行指南](cli.zh-CN.md) | [代码分析地图](../templates/architecture-map.md) · [真实案例](../examples/upstream/README.zh-CN.md) |
| 记录调查结果 | [填写证据表](cli.zh-CN.md#加入证据) | [示例数据](../examples/upstream/evidence.zh-CN.tsv) · [证据日志](../templates/evidence-log.md) |
| 决定功能取舍 | [筛选导出练习](../cases/filtered-export.zh-CN.md) | [决策报告](../templates/case-report.md) |
| 交给同事复核 | [导出和校验交接包](cli.zh-CN.md#离线交接) | [报告示例](../examples/upstream/report.zh-CN.md) · [分享前检查](compliance-and-safety.md) |

## From observation to decision

| Goal | Start here | Reference |
| --- | --- | --- |
| Compare features | [Step-by-step prompts](../prompts/README.en.md) | [Product analysis skill](../skills/competitor-software-analysis/SKILL.md) |
| Locate relevant code and tests | [CLI guide](cli.md) | [Code analysis map](../templates/en/architecture-map.md) · [Worked example](../examples/upstream/README.md) |
| Document findings | [Add evidence](cli.md#add-evidence) | [Sample data](../examples/upstream/evidence.tsv) · [Markdown log](../templates/en/evidence-log.md) |
| Decide what to build | [CSV exercise](../cases/filtered-export.md) | [Decision report](../templates/en/case-report.md) |
| Share for review | [Export and verify a bundle](cli.md#offline-handoffs) | [Example report](../examples/upstream/report.md) · [Sharing guidelines](compliance-and-safety.en.md) |

## 项目维护与协作 · Maintenance and collaboration

项目接手、团队协作和维护模板已迁至 **[Vibe Coding Standards](https://github.com/AmberHan/vibe-coding-standards/blob/main/README.zh-CN.md)**。[查看新旧入口对照](maintenance.md)。

Project handoff guides, team collaboration practices and maintenance templates moved to **[Vibe Coding Standards](https://github.com/AmberHan/vibe-coding-standards)**. See the [migration guide](maintenance.md) for direct links.

## 本仓库的维护记录 · Repository records

- [本仓维护流程](../CONTRIBUTING.zh-CN.md#本仓维护流程) · [Maintenance workflow](../CONTRIBUTING.md#maintenance-workflow) · [PR 清单 / Review checklist](../.github/PULL_REQUEST_TEMPLATE.md)

以下研究和上游记录保留当时的判断及历史路径。当前通用规范由新仓库维护。 / Research notes preserve historical decisions and paths. The standards repository maintains current guidance.

- [验证试验](dstack-pilot.md) · [扩展评估](skill-evaluation.md) · [能力货架](../registry/candidates.md) · [已采用清单](../registry/adopted.md)
- [上游同步](upstream-sync.md) · [上游登记表](../registry/upstreams.tsv) · [检查脚本](../tools/check-upstreams.sh)
- [2026-12-14 资讯补充](supplement-2026-12-14.md) · [dstack 研究简报](research-dstack-2026-12-14.md)
- [M-005 安全审计合并评估](research-m005-security-evidence-2026-12-18.md) · [Shannon 试跑验收清单](research-shannon-trial-checklist-2026-12-18.md)

本地检查命令为 `python tools/check_repo.py`。Run it from the repository root for an offline documentation check.
