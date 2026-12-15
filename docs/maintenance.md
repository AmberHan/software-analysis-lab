# 项目维护资料迁移 · Vibe Coding Standards

[中文首页](../README.zh-CN.md) · [English home](../README.md)

项目接手、团队协作和维护模板已迁至 **[Vibe Coding Standards](https://github.com/AmberHan/vibe-coding-standards/blob/main/README.zh-CN.md)**，包括 AI 编程规范、评审清单和回退流程。请按下表更新书签和项目引用。原有 `salab` 命令和配置仍可使用。

Project handoff guides, team collaboration practices and maintenance templates moved to **[Vibe Coding Standards](https://github.com/AmberHan/vibe-coding-standards)**, including AI coding guidelines, review checklists and rollback procedures. Update bookmarks and links using the table below. Existing `salab` commands and profiles still work.

## 去哪里提问题？ · Where to file an issue

| 具体问题 / Example | 维护仓库 / Owner |
| --- | --- |
| `salab takeover` 漏掉测试文件、报告证据有误、竞品分析案例或产品取舍需要改进 / Scanner, evidence, comparison or decision issue | [Software Analysis Lab](https://github.com/AmberHan/software-analysis-lab/issues) |
| 接手清单缺少回退步骤、通用评审模板需要补充 / Missing recovery steps or a reusable checklist change | [Vibe Coding Standards](https://github.com/AmberHan/vibe-coding-standards/issues) |

例如，分析结果里的目录统计有误，在这里修复扫描器。团队接手项目时应该记录哪些风险，在规范仓库讨论。原来的架构地图已分为[代码分析地图](../templates/architecture-map.md)和[项目接手地图](https://github.com/AmberHan/vibe-coding-standards/blob/main/templates/architecture-map.md)。

For an incorrect directory count, report the scanner issue here. For missing handoff questions, update the standards. The original template is now two separate maps for [code analysis](../templates/en/architecture-map.md) and [project handoffs](https://github.com/AmberHan/vibe-coding-standards/blob/main/templates/en/architecture-map.md).

[本仓如何采用规范](../CONTRIBUTING.zh-CN.md#本仓维护流程) · [How we apply the standards](../CONTRIBUTING.md#maintenance-workflow)

## 新旧路径对照 · Where to find each file

| 原路径 / Previous path | 新仓库 / New location |
| --- | --- |
| `playbooks/project-takeover/` | [项目接手](https://github.com/AmberHan/vibe-coding-standards/blob/main/guides/project-takeover/README.md) · [First week](https://github.com/AmberHan/vibe-coding-standards/blob/main/guides/project-takeover/README.en.md) · [Prompts](https://github.com/AmberHan/vibe-coding-standards/tree/main/guides/project-takeover/prompts) · [Templates](https://github.com/AmberHan/vibe-coding-standards/tree/main/guides/project-takeover/templates) |
| `docs/team-ai-workflow.md` · `docs/engineering.en.md` | [团队协作](https://github.com/AmberHan/vibe-coding-standards/blob/main/docs/team-ai-workflow.md) · [Engineering guide](https://github.com/AmberHan/vibe-coding-standards/blob/main/docs/engineering.en.md) |
| `docs/maintenance-standards.md` · `skills/project-takeover-maintenance/` | [维护规范](https://github.com/AmberHan/vibe-coding-standards/blob/main/docs/maintenance-standards.md) · [Maintenance skill](https://github.com/AmberHan/vibe-coding-standards/blob/main/skills/project-takeover-maintenance/SKILL.md) |
| `docs/multi-agent-operations.md` · `docs/extension-selection.md` | [多助手协作](https://github.com/AmberHan/vibe-coding-standards/blob/main/docs/multi-agent-operations.md) · [扩展选型](https://github.com/AmberHan/vibe-coding-standards/blob/main/docs/extension-selection.md) |
| `templates/global-agent-rules.md` · `templates/en/global-agent-rules.md` | [协作规则](https://github.com/AmberHan/vibe-coding-standards/blob/main/templates/global-agent-rules.md) · [Agent rules](https://github.com/AmberHan/vibe-coding-standards/blob/main/templates/en/global-agent-rules.md) |
| `templates/task-spec.md` · `templates/en/task-spec.md` | [任务说明](https://github.com/AmberHan/vibe-coding-standards/blob/main/templates/task-spec.md) · [Task brief](https://github.com/AmberHan/vibe-coding-standards/blob/main/templates/en/task-spec.md) |
| `templates/merge-gate.md` · `templates/en/merge-gate.md` | [合并清单](https://github.com/AmberHan/vibe-coding-standards/blob/main/templates/merge-gate.md) · [Merge checklist](https://github.com/AmberHan/vibe-coding-standards/blob/main/templates/en/merge-gate.md) |
| `templates/change-review.md` · `templates/verify-skill.md` · `templates/verify.sh` | [变更评审](https://github.com/AmberHan/vibe-coding-standards/blob/main/templates/change-review.md) · [验证模板](https://github.com/AmberHan/vibe-coding-standards/blob/main/templates/verify-skill.md) · [Verification script](https://github.com/AmberHan/vibe-coding-standards/blob/main/templates/verify.sh) |
| `prompts/07-agent-text-audit.md` · `prompts/08-security-audit.md` | [提示词 07](https://github.com/AmberHan/vibe-coding-standards/blob/main/prompts/07-agent-text-audit.md) · [提示词 08](https://github.com/AmberHan/vibe-coding-standards/blob/main/prompts/08-security-audit.md) |

[拆分前版本 / Last version before the split](https://github.com/AmberHan/software-analysis-lab/tree/c1cf754fbd79ed750b2491454797e7455ae01344) · [返回分析任务 / Analysis tasks](tasks.md)
