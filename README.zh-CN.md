# Software Analysis Lab

[English](README.md) · **简体中文**　|　[案例](cases/README.md) · [资料索引](docs/README.md) · [MIT 许可](LICENSE)

**竞品的功能到底怎么用？刚接手一个项目，第一处改动从哪里开始？**

这里有两套给产品和工程团队的 Markdown 工作流。你可以把提示词交给 AI，也可以自己填写报告。每条建议都能追溯到观察结果、推断依据或下一步验证方法。

| 你的目标 | 从这里开始 | 看完整示例 | 复制模板 |
| --- | --- | --- | --- |
| 判断哪些竞品功能值得做 | [竞品分析](prompts/README.md) | [筛选后导出 CSV](cases/filtered-export.zh-CN.md) | [竞品分析报告](templates/case-report.md) |
| 在陌生项目里完成第一次改动 | [项目接手](playbooks/project-takeover/README.md) | [接手本仓库](cases/repo-handoff.zh-CN.md) | [项目接手报告](playbooks/project-takeover/templates/takeover-report.md) |

## 一分钟试用

表格有三行，筛选后只显示两行，点「导出 CSV」也得到两行。**能据此判断筛选发生在服务端吗？**

把下面这段发给 AI，或直接[打开练习自己判断](cases/filtered-export.zh-CN.md)。无需安装工具。

```text
E01  筛选后界面显示 ID 11、13。
E02  导出的文件包含 11、13。
E03  清除筛选条件后，导出结果为 11、12、13。
E04  配置里有 export_scope = current_view。

请复核「服务端会应用筛选条件，所以不可能导出全部数据」这句话。
只使用上面的材料，按 A 已证实、B 强推断、C 待验证拆分结论。
标注证据编号，指出一处矛盾，并为导出按钮设计一个验收用例。
```

| 等级 | 可以写进报告的结论 |
| --- | --- |
| **A 已证实** | 第一次导出的 ID 与界面可见的两行完全一致。依据是 E01 和 E02。 |
| **B 强推断** | 默认导出范围可能取决于当前视图。E01–E04 相互印证。 |
| **C 待验证** | 筛选由服务端完成。需要在有权查看的实现里核对导出逻辑。 |

E03 已经推翻了「不可能导出全部数据」。即使暂时不知道内部实现，也能据此改进按钮文案并写出验收用例。

## 用到自己的项目

1. **明确决策。** 写下想弄清的功能或要交付的第一处改动，确认[授权和使用边界](docs/compliance-and-safety.md)。
2. **填写[证据日志](templates/evidence-log.md)。** 每条结论附来源，C 级结论写明最小验证步骤。
3. **复核建议。** 找出最可能改变决策的假设。功能提案附验收用例，维护改动附回滚步骤。

使用编程 Agent 时，可以让它先读[竞品分析 Skill](skills/competitor-software-analysis/SKILL.md) 或[项目维护 Skill](skills/project-takeover-maintenance/SKILL.md)，再指定输出语言。团队协作、架构地图、合并检查和工具登记表都在[资料索引](docs/README.md)。

## 参与贡献

第一次贡献可以从一个虚构反例开始。给出输入、证据等级，以及哪一步验证让你改变了判断。真实报告、抓包原文、凭据和第三方资产请留在私有环境。

[贡献指南](CONTRIBUTING.zh-CN.md) · [浏览案例](cases/README.md) · [MIT 许可证](LICENSE)
