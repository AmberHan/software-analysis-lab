# Software Analysis Lab

[English](README.md) · **简体中文**　｜　[看一份完整报告](examples/upstream/report.zh-CN.md) · [命令行指南](docs/cli.zh-CN.md) · [更多案例](cases/README.md)

**竞品怎么做？代码里有什么依据？我们的产品该怎么选？**

Software Analysis Lab 把这三个问题放进同一份分析报告。你可以只用文档和示例做产品对比，也可以用离线工具 `salab` 找到值得阅读的代码，再记录哪些结论已经证实，哪些还需要验证。

| 想解决的问题 | 从这里开始 | 最后得到什么 |
| --- | --- | --- |
| **竞品分析** · 用户在什么条件下能完成操作？ | [七步提示词](prompts/README.md) · [分析 Skill](skills/competitor-software-analysis/SKILL.md) | 可复查的功能对比表 |
| **代码分析** · 哪些文件能帮我弄清实际行为？ | [目录地图](docs/cli.zh-CN.md) · [读代码实例](examples/upstream/README.zh-CN.md) | 候选入口、相关测试和人工核实的依据 |
| **产品决策** · 这个功能值得做吗？ | [筛选导出练习](cases/filtered-export.zh-CN.md) · [决策模板](templates/case-report.md) | 取舍理由、风险和验收条件 |

> **资料迁移**　项目接手指南、AI 编程规范、评审与回退模板已迁至 [Vibe Coding Standards](https://github.com/AmberHan/vibe-coding-standards/blob/main/README.zh-CN.md)。[按原路径查找](docs/maintenance.md)。`salab takeover` 等分析命令仍在本项目维护。

## 一个产品问题，两次导出

界面上有三条任务，筛选后只剩两条。点「导出 CSV」，用户会拿到几条？在[这个练习](cases/filtered-export.zh-CN.md)里，第一次导出了两条，清除筛选后导出了三条。两次结果足以说明按钮文案可能有歧义，却还不能证明筛选发生在服务端。

我们的建议是分开显示「导出筛选结果（2 条）」和「导出全部（3 条）」。验收时核对文件里的任务编号，分页场景另测。只读案例就能完成这一步。

## 从项目目录找到值得读的代码

![早期版本的清单节选，列出了可能的启动入口 salab/\_\_main\_\_.py，并提醒读者核对测试命令。](assets/demo.zh-CN.svg)

准备好 Git 和 Python 3.10 或更高版本。下载后可以离线运行，无需安装额外的包，也不用注册 AI 账号。

```sh
git clone https://github.com/AmberHan/software-analysis-lab.git
cd software-analysis-lab
python -m salab takeover . --lang zh
```

最后一行的 `.` 代表当前目录。运行后，终端会打印一份清单。`salab` 只根据文件名和目录结构找线索，不读取源码，也不会启动项目或运行测试。

**想看自己的项目？** 把 `.` 换成项目路径即可。比如 `my-app` 和 `software-analysis-lab` 在同一层目录，留在当前目录运行下面的命令，就能得到一份 `handoff.md`。

```sh
python -m salab takeover "../my-app" --lang zh -o handoff.md
```

## 任务显示成功，为什么没收到通知？

这个仓库每周都会检查我们关注的开源项目有没有更新。发现更新时，脚本会在 GitHub 上创建一条 Issue 提醒维护者。我们曾发现，即使创建失败，任务也会显示成功。

如果今天由你接手这个问题，可以从刚才那份清单里的两个文件查起。

1. 在「GitHub 工作流」里打开 [upstream-check.yml](.github/workflows/upstream-check.yml)。找到 `run` 这一行，就能看到负责发通知的脚本 [notify-upstreams.sh](tools/notify-upstreams.sh)。
2. 在「候选测试」里打开 [test_upstreams.sh](tests/test_upstreams.sh)，搜索 `create-error`。这个用例模拟了创建 Issue 失败的情况。

修复后，能保证下次一定收到提醒吗？[这次复盘](examples/upstream/README.zh-CN.md)把答案分成了三部分。

| 把握有多大 | 报告里怎么写 |
| --- | --- |
| **A · 已证实** | 同样模拟创建失败，旧流程返回成功，新脚本返回了测试设定的错误码 4。 |
| **B · 有依据的推断** | 维护者查看失败任务时，应该更容易发现漏发的提醒。 |
| **C · 待验证** | 线上任务有权限创建 Issue 吗？等下次确有更新时，核对任务记录和 Issue 链接。 |

### 自己生成这份报告

回到仓库根目录，用[填好的五条记录](examples/upstream/evidence.zh-CN.tsv)生成 `review.md`，再打开它看看。和[当时的报告](examples/upstream/report.zh-CN.md)相比，文件数量可能已随版本变化。

```sh
python -m salab report . --lang zh --evidence examples/upstream/evidence.zh-CN.tsv -o review.md
```

结论和等级由你填写。`salab` 检查表格格式，遇到 C 级结论时会要求写明下一步怎么验证。已有文件不会被覆盖，重复运行时请换个输出文件名。

## 接下来想做什么？

- **把分析交给同事复查**　用[离线交接包](docs/cli.zh-CN.md#离线交接)一起导出报告和证据表。
- **让 AI 协助对比**　运行 `python -m salab prompt build . --task compare --lang zh`，在本地预览[分析提示词](docs/cli.zh-CN.md#按任务组合提示词)。命令不会把内容发给模型。

分享报告或提示词前，检查文件名和记录里有没有私人信息，并确认[哪些材料可以公开](docs/compliance-and-safety.md)。

## 参与开源协作

本项目按 [Vibe Coding Standards](https://github.com/AmberHan/vibe-coding-standards) 维护。提交前先明确要保留的行为，使用同一组输入复查结果，并说明如何回退。具体命令见[本仓维护流程](CONTRIBUTING.zh-CN.md#本仓维护流程)。

欢迎补充一个小案例、改进翻译，或为漏掉的测试文件补一条识别规则。可以从[入门任务](ROADMAP.md)挑一项，对照[模块导读](docs/modules.md)找到相关代码，再按[贡献指南](CONTRIBUTING.zh-CN.md)提交。

[按任务找资料](docs/tasks.md) · [文档索引](docs/README.md) · [更新记录](CHANGELOG.md) · [私下反馈](SECURITY.md) · [MIT 许可](LICENSE)
