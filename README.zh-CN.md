# Software Analysis Lab

[English](README.md) · **简体中文**　｜　[快速开始](#快速开始) · [命令行指南](docs/cli.zh-CN.md) · [全部文档](docs/README.md)

**Software Analysis Lab 帮产品和研发团队做三件事：竞品分析、代码逆向、产品规划。** 看清竞品到底支持什么，逆向读懂陌生代码和安装包，再把证据变成「做不做、先验证什么」的决定。本地离线运行，每条结论都能追到原文出处或代码行号。

## 三个方向

| 方向 | 你手头有什么 | 你能得到什么 |
| --- | --- | --- |
| **竞品分析** | 几款产品的介绍、帮助文档、官网链接或安装包 | 一张[带出处的对比表](docs/automatic-analysis.md#一条命令生成竞品分析)：谁声称支持、谁没提到、谁的资料自相矛盾，逐条可按编号查原文。安装包不用安装就能先看[名称、版本、系统要求和资源占用](docs/packages.md)。 |
| **代码逆向** | 一个刚下载的开源项目、一段准备修改的代码、一个 Android / iOS / Windows 安装包 | [代码阅读清单](docs/cli.zh-CN.md)（可能的启动入口、主要目录、现成测试）、[改动影响清单](docs/automatic-analysis.md#从一处改动追到测试)（指定函数，查调用方和候选测试，具体到文件和行号）、安装包信息清单。 |
| **产品规划** | 上面两条的证据，加上你的用户需求和实现成本 | 一项有依据的取舍：用[决策模板](templates/case-report.md)写清谁会受益、要花多少精力、怎样才算做好，以及下一次先验证哪个用户任务。 |

三个方向可以只做一个，也可以串起来：竞品分析发现差距，代码逆向估改动影响，产品规划定投入顺序。

> **当前能力与规划**　代码逆向目前支持源码语义反查、仓库盘点和安装包信息读取；**反编译在规划中**，见[路线图](ROADMAP.md)。竞品分析需要你提供资料，不会自行发现竞品或操作应用；「未找到」只表示资料没说明，不等于产品不支持。

## 从资料到报告

按手头的材料选一条路线就能开始。实线表示分析过程，虚线表示 AI 提示词、Skill 和开源项目跟踪能提供的帮助。

```mermaid
flowchart TD
    A[分析对象] --> B[产品资料]
    A --> C[软件安装包]
    A --> D[开源项目及源码]

    B --> E[竞品分析]
    C --> F[安装包分析]
    D --> G[架构与源码分析]

    E --> H[证据管理]
    F --> H
    G --> H

    H --> I[产品决策]
    I --> J[分析报告与成果交付]

    K[AI 提示词与 Skill] -.-> E
    K -.-> G
    K -.-> I

    L[开源项目跟踪] -.-> K

    classDef input fill:#e8f1ff,stroke:#5684be,color:#193d68
    classDef outcome fill:#def7ec,stroke:#37917b,color:#105847
    class B,C,D input
    class I,J outcome
```

## 核心功能

| 功能 | 做什么 |
| --- | --- |
| 竞品对比 `compare` | 对比多款产品的资料或公开网页，生成带证据编号的对比表，标出声称支持、计划中、未找到和资料冲突。 |
| 安装包分析 `package` | 不安装先读 APK、AAR、APKS、XAPK、IPA、EXE、MSIX、APPX 的名称、版本、系统要求、大小和资源占用。 |
| 仓库盘点 `takeover` / `architecture` | 列出可能的启动入口、主要目录、现成测试和工作流，帮你选先读哪些文件。 |
| 源码语义 `semantic` | 查看函数定义，指定函数反查调用方和候选测试；Python 直接支持，JavaScript / TypeScript 需额外配置。 |
| 证据与交付 `init` / `report` / `verify` | 证据按 A（直接观察）、B（有依据的推断）、C（待验证）分级；报告与证据打包交接，接收方离线校验完整性。 |
| 提示词组合 `prompt` | 按任务和项目线索离线组合可复核的 AI 提示词，可附加本地 Skill 文本。 |
| Skill 更新 `update` | 联网预览、同步已选 Skill 和项目源码，离线查版本，支持回退；遇到本地修改不直接覆盖。 |

本仓库还会每周检查[已登记的开源项目](registry/upstreams.tsv)，有更新时提醒维护者复核，由维护者决定是否调整分析方法和提示词。[模块导读](docs/modules.md)介绍各命令的分工。

## 快速开始

### 直接交给 AI 助手

如果你已经有产品资料，可以把脱敏后的内容连同下面这段话发给 AI 助手，无需安装工具。

```text
第一份是我们的产品资料，其余是竞品资料。请做一张功能对比表。
同一个功能有不同叫法时，放在同一行，保留各自的原名。
列出最值得我们关注的差异（最多三项），说明它们会影响哪些用户。
每项附上原文出处。资料不足时，写明还需要实际试什么。
建议哪些功能值得做、哪些可以先放一放，并解释原因。
```

需要更细的引导，可以[按步骤复制提示词](prompts/README.md)。如果助手能读取这个仓库，也可以让它使用[竞品分析 Skill](skills/competitor-software-analysis/SKILL.md)，按同一套流程整理资料、比较功能和复核结论。

### 在自己的电脑上跑一次

准备好 Git 和 Python 3.10 或更高版本。下面的命令用仓库自带的三份虚构产品说明生成对比表。下载后可以离线运行，无需 AI 账号。

```sh
git clone https://github.com/AmberHan/software-analysis-lab.git
cd software-analysis-lab
python -m salab compare Atlas=examples/compare/atlas.md Birch=examples/compare/birch.md Cedar=examples/compare/cedar.html --lang zh
```

看看结果里的“CSV 导出”一行。Atlas 明确不支持，Birch 和 Cedar 都声称支持。追到证据 E004 就能看到 Atlas 资料里的原文。下一步可以选一个具体任务，例如拿同一份数据在 Birch 和 Cedar 各导出一次，对比字段和格式。

要分析自己的资料，按 `产品名=文件路径` 逐个替换输入，把自己的产品放在第一位。支持纯文本、Markdown 和 HTML。截图请先整理成文字。想保存结果，在命令末尾加上 `-o comparison.md`。

<details>
<summary><strong>分析安装包、查看源码或导出报告</strong></summary>

在仓库根目录选择需要的命令。把安装包路径换成自己的文件。`.` 代表当前项目，可以替换成其他项目的目录。

```sh
# 核对应用版本和资源占用
python -m salab package "demo.apk" --lang zh

# 找到入口和测试，再查看目录分布
python -m salab takeover . --lang zh
python -m salab architecture . --lang zh

# 查看函数定义，或只追踪某个函数的调用方
python -m salab semantic . --lang zh
python -m salab semantic . --focus salab.inventory.scan --lang zh

# 把项目概况保存为报告
python -m salab report . --lang zh -o report.md
```

[支持的安装包格式](docs/packages.md)包括 Android 的 APK、AAR、APKS、XAPK，iOS 的 IPA，以及 Windows 的 EXE、MSIX、APPX。显示的信息随格式和平台而异。

源码分析可直接读取 Python，[JavaScript 和 TypeScript 需要额外配置](docs/automatic-analysis.md#可选的-javascript-与-typescript)。分析过程中不会启动目标项目，运行时才确定的调用可能遗漏。

[对比公开网页](docs/automatic-analysis.md#一条命令生成竞品分析) · [给报告补充证据](docs/cli.zh-CN.md#加入证据) · [定制 AI 提示词](docs/cli.zh-CN.md#按任务组合提示词)

</details>

<details>
<summary><strong>更新本地 Skill 和项目源码</strong></summary>

GitHub Actions 每周检查上游。要把更新用到自己的电脑上，在仓库目录运行以下命令。

```sh
python -m salab skill list --lang zh     # 离线查看可下载指南和候选工具
python -m salab update           # 联网预览
python -m salab update --apply   # 首次安装竞品分析 Skill，以后同步已选来源
python -m salab update --status  # 离线检查本地版本
```

[按需技能库](docs/cli.zh-CN.md#按需技能库)支持单次下载。竞品对比和安装包分析会在终端提示缺失的可选指南，默认跳过。生成 AI 提示词时也会给出询问建议。

想同时更新源码，在干净的 `main` 上运行 `python -m salab update --project --apply`。订阅其他项目的 Skill、生成提示词和回退的方法见[本地更新指南](docs/cli.zh-CN.md#本地更新)。

</details>

> **资料迁移**　项目接手、团队协作和维护模板已迁至 **[Vibe Coding Standards](https://github.com/AmberHan/vibe-coding-standards/blob/main/README.zh-CN.md)**，今后在该项目中独立更新。[按原路径查找资料](docs/maintenance.md)

[分享前检查](docs/compliance-and-safety.md) · [模块导读](docs/modules.md) · [开源参考](docs/analysis-sources.md) · [路线图](ROADMAP.md) · [贡献与维护](CONTRIBUTING.zh-CN.md#本仓维护流程) · [更新记录](CHANGELOG.md) · [私下反馈](SECURITY.md) · [MIT 许可](LICENSE)
