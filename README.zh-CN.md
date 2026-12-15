# Software Analysis Lab

[English](README.md) · **简体中文**　｜　[看一份完整报告](examples/upstream/report.zh-CN.md) · [命令行指南](docs/cli.zh-CN.md) · [更多案例](cases/README.md)

**刚接手一个陌生的代码仓库，先看哪些文件？**

`salab` 是一个离线运行的 Python 命令行工具。给它一个项目目录，它会把可能的启动入口、测试文件和自动化任务列成一份 Markdown 清单。你还可以把调查结果整理成报告，让同事知道你查过什么、发现了什么、下一步该验证什么。

![早期版本的清单节选，列出了可能的启动入口 salab/\_\_main\_\_.py，并提醒读者核对测试命令。](assets/demo.zh-CN.svg)

## 用这个仓库试一次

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

- **交接自己的项目**　按[第一周指南](playbooks/project-takeover/README.md)记录启动方法和已知问题，用[离线交接包](docs/cli.zh-CN.md#离线交接)把报告和记录一起交给同事。
- **和 AI 一起修复问题**　运行 `python -m salab prompt build . --task fix --lang zh`，先在本地预览[针对这个项目的提示词](docs/cli.zh-CN.md#按任务组合提示词)。命令不会把内容发给模型。
- **分析一项产品功能**　试试[筛选后，CSV 里有哪些行？](cases/filtered-export.zh-CN.md) 只看三条数据，练习判断哪些结论有依据。无需安装工具。

分享报告或提示词前，检查文件名和记录里有没有私人信息，并确认[哪些材料可以公开](docs/compliance-and-safety.md)。

## 参与开源协作

欢迎补充一个小案例、改进翻译，或为漏掉的测试文件补一条识别规则。可以从[入门任务](ROADMAP.md)挑一项，对照[模块导读](docs/modules.md)找到相关代码，再按[贡献指南](CONTRIBUTING.zh-CN.md)提交。

[按任务找资料](docs/tasks.md) · [文档索引](docs/README.md) · [更新记录](CHANGELOG.md) · [私下反馈](SECURITY.md) · [MIT 许可](LICENSE)
