# Software Analysis Lab

[English](README.md) · **简体中文** · [按任务选择](docs/tasks.md) · [命令行](docs/cli.zh-CN.md) · [案例](cases/README.md) · [参与贡献](CONTRIBUTING.zh-CN.md) · [MIT 许可](LICENSE)

**接手陌生项目，先生成一份 Markdown 交接清单。** 找到可能的入口、测试和工作流，再把观察结果、推断依据和待验证事项分开记录。

![salab 项目接手清单，展示候选入口、测试数量和下一步验证](assets/demo.zh-CN.svg)

## 在本仓库试一次

准备 Git 和 Python 3.10+，打开终端执行以下命令。下载仓库后，最后一条命令可以离线运行，无需安装依赖或注册 AI 账号。

```sh
git clone https://github.com/AmberHan/software-analysis-lab.git
cd software-analysis-lab
python -m salab takeover . --lang zh
```

工具只盘点目录项，不执行目标项目的代码。清单里的**候选路径**需要人工核实，运行项目命令前请先确认用途。

想在任意目录调用 `salab`，可在虚拟环境中执行 `python -m pip install .`。语言选择、输出文件和排除规则见[命令行指南](docs/cli.zh-CN.md)。

| 想做什么 | 在仓库根目录运行 |
| --- | --- |
| 找到接手起点 | `python -m salab takeover . --lang zh` |
| 查看目录和依赖清单分布 | `python -m salab architecture . --lang zh` |
| 新建本地证据日志 | `python -m salab init` |
| 用示例证据生成报告 | `python -m salab report . --lang zh --evidence examples/upstream/evidence.zh-CN.tsv -o review.md` |
| [打包离线交接材料](docs/cli.zh-CN.md#离线交接) | `python -m salab report . --lang zh --evidence examples/upstream/evidence.zh-CN.tsv --bundle .handoff` |
| 在接收端核对文件 | `python -m salab verify .handoff` |

## 真实案例：任务显示成功，通知去哪儿了？

本仓库的每周任务在创建 GitHub Issue 失败时仍可能显示成功。我们用本地模拟复现了问题，并用七种场景验证了修复。[查看复盘](examples/upstream/README.zh-CN.md) · [查看原始证据表](examples/upstream/evidence.zh-CN.tsv) · [打开生成的报告](examples/upstream/report.zh-CN.md)

| 等级 | 这次复盘中的例子 |
| --- | --- |
| **A 已证实** | 模拟创建 Issue 失败时，脚本现在会返回测试设置的错误码。 |
| **B 强推断** | 查看失败任务的维护者应该能发现通知异常。 |
| **C 待验证** | 线上任务是否有权限创建 Issue？需在下次真实更新后核对运行结果和 Issue 链接。 |

命令行工具校验证据表格式并生成报告，结论是否成立由评审人判断。

## 配合 AI 或手工使用

| 目标 | 工作流 | Agent Skill | 交付模板 |
| --- | --- | --- | --- |
| 接手项目 | [接手指南](playbooks/project-takeover/README.md) | [项目维护](skills/project-takeover-maintenance/SKILL.md) | [接手报告](playbooks/project-takeover/templates/takeover-report.md) |
| 对比产品行为 | [七步提示词](prompts/README.md) | [竞品分析](skills/competitor-software-analysis/SKILL.md) | [决策报告](templates/case-report.md) |

也可以先做一道[筛选后导出 CSV 的练习](cases/filtered-export.zh-CN.md)。真实数据留在私有环境，使用前确认[授权和使用边界](docs/compliance-and-safety.md)。

[资料索引](docs/README.md) · [路线图和入门任务](ROADMAP.md) · [更新记录](CHANGELOG.md) · [私下反馈](SECURITY.md)
