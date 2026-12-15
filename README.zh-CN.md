# Software Analysis Lab

[English](README.md) · **简体中文**　｜　[快速开始](#快速开始) · [命令行指南](docs/cli.zh-CN.md) · [全部文档](docs/README.md)

**竞品有哪些功能值得跟进？一个开源项目里，哪些设计值得借鉴？**

Software Analysis Lab 帮你把几款产品放在一起比较，查清手里的安装包是什么版本，或找到实现某个功能的关键代码。把发现和依据一起交给团队，大家就能对照原文和代码讨论下一步做什么。

## 能帮我做什么？

| 手头的材料 | 我能得到什么？ |
| --- | --- |
| **几款产品的介绍、帮助文档或官网链接** | 一张[功能对比表](docs/automatic-analysis.md#一条命令生成竞品分析)。各家说自己支持哪些功能？哪些还在计划中？资料有出入时，可以按编号查原文。 |
| **一个 Android、iOS 或 Windows 安装包** | 一份[应用信息清单](docs/packages.md)。不用安装，先看应用名称、版本、系统要求和文件大小。部分格式还能看出图片、音视频等资源占了多少空间。 |
| **刚下载的开源项目** | 一份[代码阅读清单](docs/cli.zh-CN.md)。列出可能的启动入口、主要目录和现成的测试，帮你选出最先要读的几个文件。 |
| **一段准备修改的代码** | 一份[改动影响清单](docs/automatic-analysis.md#从一处改动追到测试)。指定一个函数，就能查到哪些模块和测试可能用到了它，具体到文件和行号。 |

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

## 这些发现，怎么用起来？

**决定哪些功能值得做。** 同一个功能，各家的叫法可能不同。把它们放在一行比较，标着“未找到”的先去实际试一下。确认有差距后，再用[决策模板](templates/case-report.md)写清谁会受益、要花多少精力、怎样才算做好了。

**让同事看懂你的判断。** 把亲自验证过的结果、根据资料做出的推断、仍需确认的问题分开记录。将[报告和依据一起交给同事](docs/cli.zh-CN.md#离线交接)，对方可以离线查看，并检查收到的文件是否完整。

**持续关注值得借鉴的项目。** 本仓库每周检查[已登记的开源项目](registry/upstreams.tsv)。有更新时会提醒维护者复核，由维护者决定是否调整分析方法和提示词。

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

准备好 Git 和 Python 3.10 或更高版本。下面的命令用仓库自带的两份产品说明生成对比表，结果直接显示在终端。下载后可以离线运行，无需 AI 账号。

```sh
git clone https://github.com/AmberHan/software-analysis-lab.git
cd software-analysis-lab
python -m salab compare Atlas=examples/compare/atlas.md Birch=examples/compare/birch.md --lang zh
```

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
python -m salab update           # 联网预览
python -m salab update --apply   # 首次安装竞品分析 Skill，以后同步已选来源
python -m salab update --status  # 离线检查本地版本
```

想同时更新源码，在干净的 `main` 上运行 `python -m salab update --project --apply`。订阅其他项目的 Skill、生成提示词和回退的方法见[本地更新指南](docs/cli.zh-CN.md#本地更新)。

</details>

> **资料迁移**　项目接手、团队协作和维护模板已迁至 **[Vibe Coding Standards](https://github.com/AmberHan/vibe-coding-standards/blob/main/README.zh-CN.md)**，今后在该项目中独立更新。[按原路径查找资料](docs/maintenance.md)

[分享前检查](docs/compliance-and-safety.md) · [模块导读](docs/modules.md) · [开源参考](docs/analysis-sources.md) · [路线图](ROADMAP.md) · [贡献与维护](CONTRIBUTING.zh-CN.md#本仓维护流程) · [更新记录](CHANGELOG.md) · [私下反馈](SECURITY.md) · [MIT 许可](LICENSE)
