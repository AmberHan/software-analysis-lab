# Software Analysis Lab

[English](README.md) · **简体中文**　｜　[命令行指南](docs/cli.zh-CN.md) · [安装包分析](docs/packages.md) · [全部文档](docs/README.md)

**一套开源的软件分析工具，帮你对比竞品功能、核对应用版本、读懂代码调用关系，判断哪些设计值得借鉴。**

只有产品资料，可以先做功能对比。有安装包，可以核对具体版本和资源构成。有源码，还能追踪实现位置和改动影响。三种分析可以独立使用。

## 功能模块

### 竞品分析与产品决策

| 能力 | 能帮你做什么 | 怎么用 |
| --- | --- | --- |
| **多产品功能对比** | 从说明文档或指定的公开网页提取功能，逐项标明支持、不支持、计划中、仅提及、未找到或资料冲突 | [自动对比](docs/automatic-analysis.md#一条命令生成竞品分析) |
| **功能别名匹配** | 按你指定的功能和别名合并检索，汇总同一产品的多份资料 | [指定对比维度](docs/automatic-analysis.md) |
| **结论溯源** | 按证据编号查看匹配到的原文和位置。找不到描述时列出查过的资料，保留待验证项 | [核对证据](docs/cli.zh-CN.md#加入证据) |
| **用户流程分析** | 根据截图说明和操作记录，梳理入口、步骤、前置条件、套餐限制和异常情况 | [AI 辅助盘点](skills/competitor-software-analysis/SKILL.md) |
| **产品取舍** | 自动列出待核实的差异和建议复测项，再结合用户价值、成本和风险确定优先级与验收标准 | [决策模板](templates/case-report.md) |

### 源码、架构与变更影响

| 能力 | 能帮你做什么 | 怎么用 |
| --- | --- | --- |
| **项目入口定位** | 候选启动入口、项目配置、测试文件、自动化工作流 | [项目盘点](docs/cli.zh-CN.md) · `takeover` |
| **架构盘点** | 顶层目录分布、源码类型、构建清单和工具线索 | [目录地图](docs/cli.zh-CN.md) · `architecture` |
| **定义与调用定位** | 函数、类、方法、导入与调用位置，精确到文件和行号 | [源码分析](docs/automatic-analysis.md) · `semantic` |
| **核心函数识别** | 按调用方数量排列的定义，以及函数参数、分支、循环、返回和异常统计 | [代码结构](docs/automatic-analysis.md#从一处改动追到测试) |
| **变更影响分析** | 反向追踪直接和间接调用方，列出可能受影响的入口和测试，标明未解析的调用数量 | [影响分析](docs/automatic-analysis.md#从一处改动追到测试) · `--focus` |

`takeover` 和 `architecture` 只盘点路径。`semantic` 读取 Python 源码，也可配置 [JavaScript / TypeScript](docs/automatic-analysis.md#可选的-javascript-与-typescript)。静态分析不会运行目标项目，动态调用可能遗漏。

### 安装包分析

无需安装或启动应用，即可在本地读取[安装包信息](docs/packages.md)。可用字段取决于包格式和运行平台。

| 平台 | 支持格式 | 能查到什么 |
| --- | --- | --- |
| Android | APK、AAR、APKS、XAPK | 包名、版本、构建号、SDK 要求、原生库架构或分包信息 |
| iOS | IPA | 应用名称、标识、版本、构建号、最低系统版本 |
| Windows | EXE、MSIX、APPX | 处理器架构、产品名称、版本和发布方等可用信息 |

所有格式均可计算文件大小和 SHA-256。归档类安装包还可以按媒体、资源、程序文件等类别统计文件数量和体积。功能是否对用户开放，需要结合产品说明或实际操作确认。

### AI 辅助、报告与协作

| 能力 | 可以直接做什么 |
| --- | --- |
| [生成 AI 提示词](docs/cli.zh-CN.md#按任务组合提示词) | 根据项目结构生成项目盘点、竞品对比、缺陷修复、重构或资料复核指令。查看、启用、停用和回退自定义提示词扩展。 |
| [复核分析结论](prompts/README.md) | 用分步提示词检查遗漏、过度推断和证据缺口。区分已证实、有依据的推断、待验证三类结论。 |
| [生成分析报告](docs/cli.zh-CN.md#加入证据) | 用 `init` 建证据表，用 `report` 汇总项目地图和证据。竞品、源码和安装包分析也能导出 JSON。 |
| [离线交接与校验](docs/cli.zh-CN.md#离线交接) | 用 `--bundle` 打包报告、可选证据表和文件清单，用 `verify` 检查文件完整性及证据格式。 |
| [跟踪开源项目更新](docs/upstream-sync.md) | 仓库每周检查已登记的上游项目，发现更新后提醒维护者复核，也可手动触发。 |

> **资料迁移**　项目接手、团队协作和维护模板已迁至 **[Vibe Coding Standards](https://github.com/AmberHan/vibe-coding-standards/blob/main/README.zh-CN.md)**，今后在该项目中独立更新。[按原路径查找资料](docs/maintenance.md)

## 快速使用

**直接用 AI 分析**　让能读取本仓库的 AI 助手参考[竞品分析 Skill](skills/competitor-software-analysis/SKILL.md)，提供已授权、已脱敏的资料和你需要做的决定。也可以直接复制[分步提示词](prompts/README.md)。本地命令不会自动调用大模型。

**在本地运行**　准备 Git 和 Python 3.10+。以下命令无需模型账号，下载后可离线运行。

```sh
git clone https://github.com/AmberHan/software-analysis-lab.git
cd software-analysis-lab
python -m salab --help
```

按需要选一条命令。`.` 代表当前项目，换成自己的目录即可。

```sh
# 生成竞品功能对比表。第一个产品是基准
python -m salab compare Atlas=examples/compare/atlas.md Birch=examples/compare/birch.md --lang zh

# 找到项目入口和候选测试
python -m salab takeover . --lang zh

# 反查指定函数的调用方
python -m salab semantic . --focus salab.inventory.scan --lang zh
```

用自己的资料时，按 `产品名=路径` 替换输入，支持纯文本、Markdown 和 HTML。截图请先整理成文字。要分析本地安装包，运行 `python -m salab package "文件路径" --lang zh`。以上分析命令默认在终端显示结果，追加 `-o result.md` 可保存为新文件。

[完整命令与参数](docs/cli.zh-CN.md) · [网页输入与源码分析](docs/automatic-analysis.md) · [分享前检查](docs/compliance-and-safety.md)

---

本项目遵循 Vibe Coding Standards，具体检查与评审要求见[本仓维护流程](CONTRIBUTING.zh-CN.md#本仓维护流程)。

[模块导读](docs/modules.md) · [开源参考](docs/analysis-sources.md) · [路线图](ROADMAP.md) · [贡献指南](CONTRIBUTING.zh-CN.md) · [更新记录](CHANGELOG.md) · [私下反馈](SECURITY.md) · [MIT 许可](LICENSE)
