# Software Analysis Lab

[English](README.md) · **简体中文**　｜　[命令行指南](docs/cli.zh-CN.md) · [自动分析](docs/automatic-analysis.md) · [全部文档](docs/README.md)

**对比竞品功能，追踪源码调用，决定下一版做什么。**

给 `salab` 两份产品说明，它会列出功能差异，标明每条判断的出处。给它一个代码目录，它能找到函数定义、调用位置，以及修改一处代码可能影响的其他模块。

## 功能模块

| 功能 | 你可以用它做什么 | 得到什么 |
| --- | --- | --- |
| [竞品分析](docs/automatic-analysis.md#一条命令生成竞品分析) | 对比自己的产品与多款竞品，找出谁支持、谁计划做、谁没提到 | 功能对比表、原文摘录、待核实项 |
| [项目结构](docs/cli.zh-CN.md) | 拿到陌生仓库，快速找到程序入口、配置和测试 | 目录地图、优先阅读的文件 |
| [安装包分析](docs/packages.md) | 用 `salab package demo.apk --lang zh` 核对 Android、iOS 或 Windows 应用版本 | 包标识、版本、架构、文件摘要和可用的资源分类统计 |
| [源码分析](docs/automatic-analysis.md#从一处改动追到测试) | 修改一个函数前，找出哪些模块直接或间接调用它 | 调用路径、文件名、行号 |
| [证据管理](templates/evidence-log.md) | 区分实测结果、资料推断和未知项 | 每条结论的来源和复核方法 |
| [产品决策](templates/case-report.md) | 结合用户需求和开发成本，决定哪些功能值得借鉴、改进或暂缓 | 优先级、取舍理由、验收条件 |
| [AI 辅助分析](prompts/README.md) | 用现成的提示词让 AI 整理操作流程、找出遗漏 | 可复用的分析指令和评审问题 |
| [报告与交接](docs/cli.zh-CN.md#离线交接) | 把报告和证据打包给同事，校验收到的文件 | Markdown 报告、证据表、校验清单 |

> **资料迁移**　项目接手、团队协作和维护模板已迁至 **[Vibe Coding Standards](https://github.com/AmberHan/vibe-coding-standards/blob/main/README.zh-CN.md)**，今后在该项目中独立更新。[按原路径查找资料](docs/maintenance.md)

## 友商相册怎么做人脸分类？

**同一个人被分成了两个相册，用户怎么把照片归到一起？** 两款产品都写着“支持人脸自动分组”，但只有一家说明了怎么把两组照片合并。

用[我们的相册说明](examples/albums/ours.zh-CN.txt)和[友商的相册说明](examples/albums/peer.zh-CN.txt)试一下。两份资料都是虚构的，只用文字就能完成对比，无需上传照片。

```mermaid
flowchart LR
    A["我们的相册说明"] --> C["salab compare<br/>逐项对比功能"]
    B["友商的相册说明"] --> C
    C --> D["两份说明都有<br/>自动分组、移出误分照片"]
    C --> E["只有友商提供合并入口<br/>选中两组 → 合并"]
    E -.-> F["还需实测<br/>合错了能撤销吗？"]
    classDef gap fill:#fff1d6,stroke:#b7791f,color:#713f12
    classDef action fill:#d9f5ec,stroke:#16866a,color:#134e4a
    class E gap
    class D action
```

**先跑一次。** 准备好 Git 和 Python 3.10+，在终端执行以下命令。已经下载项目的读者直接在仓库根目录运行最后一行。

```sh
git clone https://github.com/AmberHan/software-analysis-lab.git
cd software-analysis-lab
python -m salab compare 我们=examples/albums/ours.zh-CN.txt 友商=examples/albums/peer.zh-CN.txt --lang zh
```

**怎么看结果？** 在报告中找到“合并人物相册”，按编号 `E003` 和 `E004` 查原文。我们的说明明确写了暂不支持，友商写了操作步骤。两边都没提到能否撤销合并，这一点需要实测。

**换成自己的产品。** 把第一份资料留给自己的产品，其余按 `产品名=文件路径` 添加。支持纯文本、Markdown 和 HTML。截图里的操作说明先转成文字。想只看某个功能，加上 `--feature "合并人物相册"`。想保存报告，加上 `-o comparison.md`。

## 有源码，怎么找到功能的实现？

在项目根目录运行下面的命令。第一条列出本项目的定义和调用关系，第二条追踪哪些地方用到了目录扫描函数 `scan`。

```sh
python -m salab semantic . --lang zh
python -m salab semantic . --focus salab.inventory.scan --lang zh
```

例如，报告会指向生成提示词的 `salab.prompt.compose`。如果你准备调整目录扫描规则，就知道还要检查生成的提示词有没有变化。

把 `.` 换成自己的代码目录，再用报告中的函数全名替换 `salab.inventory.scan`。Python 源码可以直接分析，[JavaScript 和 TypeScript](docs/automatic-analysis.md#可选的-javascript-与-typescript) 需要额外配置。静态分析不会运行目标程序，动态调用可能遗漏。

## 把分析结果变成开发任务

将值得做的差异写进[决策模板](templates/case-report.md)。比如，先验证用户是否经常遇到重复人物相册，再决定是否开发合并功能。验收时核对合并前后照片有没有丢失，以及误合并后能否恢复。

[使用 AI 协助分析](skills/competitor-software-analysis/SKILL.md) · [导出报告与证据](docs/cli.zh-CN.md#离线交接) · [分享前检查](docs/compliance-and-safety.md)

---

本项目遵循 Vibe Coding Standards，具体检查与评审要求见[本仓维护流程](CONTRIBUTING.zh-CN.md#本仓维护流程)。

[模块导读](docs/modules.md) · [开源参考](docs/analysis-sources.md) · [路线图](ROADMAP.md) · [贡献指南](CONTRIBUTING.zh-CN.md) · [更新记录](CHANGELOG.md) · [私下反馈](SECURITY.md) · [MIT 许可](LICENSE)
