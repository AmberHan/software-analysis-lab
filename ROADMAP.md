# Roadmap · 路线图

[English home](README.md) · [中文首页](README.zh-CN.md) · [Contribute](CONTRIBUTING.md) · [贡献指南](CONTRIBUTING.zh-CN.md)

## 0.1 · Offline handoffs / 离线交接

- [x] Generate a directory map and Markdown checklist in two languages. / 双语目录地图与接手清单。
- [x] Attach evidence and require a next check for grade C. / 附证据表并校验 C 级验证方法。
- [x] Document a real maintenance decision with a reproducer. / 用可复现案例说明一次真实维护决策。

## Next · Starter tasks / 适合首次贡献的任务

Pick one row. Reproduce it with synthetic data, document the expected output and submit a focused PR. / 任选一项，用虚构数据复现，写明预期输出并单独提交 PR。

| Task / 任务 | Acceptance check / 验收方式 |
| --- | --- |
| Add a small Go project example / 增加 Go 示例 | Show a main package and one test, with both language reports. / 两版报告均列出入口和测试。 |
| Recognize a missing test naming convention / 补充测试命名规则 | Include a match and a counterexample in [CLI tests](tests/test_cli.py). / 增加一个命中用例和一个反例。 |
| Review a translation / 复核翻译 | Run both command examples and compare evidence grades. / 运行两种语言示例，核对证据等级。 |

## Before 1.0 · 稳定版目标

- Evaluate the product analysis skill on authorized examples. Track unsupported claims, missed features and review time. / 用独立授权案例评测竞品分析 Skill，记录无依据结论、遗漏和复核耗时。
- Define compatibility for the TSV schema and CLI output before adding automated consumers. / 明确证据表与命令输出的兼容规则。
- Verify installation and a real handoff on Windows, Linux and macOS. / 三个平台均验证安装和实际交接流程。
- Add decompilation to the code reverse-engineering direction, starting from packages the user is authorized to inspect. / 为代码逆向方向补上反编译能力，从用户有权查看的安装包开始。

These are proposed milestones without release dates. / 以上为计划，尚未设定发布日期。
