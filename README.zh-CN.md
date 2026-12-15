# Software Analysis Lab

[English](README.md) · **简体中文**　｜　[命令行指南](docs/cli.zh-CN.md) · [报告示例](examples/upstream/report.zh-CN.md) · [文档索引](docs/README.md)

**用产品资料比较功能，沿着源码查找实现依据，再决定哪些功能值得做。**

Software Analysis Lab 是一套开源的竞品分析、代码分析和产品决策工具。产品经理可以拿着截图和帮助文档做功能对比，开发者可以在本地用 `salab` 查找相关代码。两边的发现都能写进同一份证据表，方便团队复核。

## 功能模块

| 模块 | 能帮你做什么 | 你会得到什么 |
| --- | --- | --- |
| [竞品分析](prompts/README.md) | 比较多个产品完成同一任务的条件、步骤和限制 | 功能对比表、资料出处、待核实的差异 |
| [项目结构](docs/cli.zh-CN.md) | 盘点陌生仓库，从目录、配置和测试文件找到阅读起点 | 目录地图、候选入口和测试清单 |
| [源码分析](templates/architecture-map.md) | 追踪函数定义与调用，评估修改可能影响哪些模块 | 文件与行号、候选调用关系、待验证的路径 |
| [证据管理](templates/evidence-log.md) | 把观察、推断和未知项分开，给结论附上依据 | 可追溯的证据表和下一步验证方法 |
| [产品决策](templates/case-report.md) | 结合用户价值、开发成本和风险，决定借鉴、改进、暂缓或放弃 | 功能优先级、取舍理由和验收条件 |
| [AI 辅助分析](docs/cli.zh-CN.md#按任务组合提示词) | 按任务和项目特征生成提示词，供你审阅后交给 AI | 可编辑的分析指令和复核问题 |
| [报告与交接](docs/cli.zh-CN.md#离线交接) | 汇总项目地图和证据，交给同事离线复查 | Markdown 报告、证据表和文件校验清单 |

## 从你的任务开始

### 我想对比几款产品

**只有截图和说明文档，也能直接开始。** 先选一个用户任务，例如“收藏日程后，用户怎样收到提醒？”。用相同条件逐个对比产品，避免把“可以收藏”和“会主动提醒”当成同一项能力。

1. 打开[七步分析提示词](prompts/README.md)，用 00、01 确定范围，记录每款产品的操作和结果。
2. 把每条观察和出处写进[证据日志](templates/evidence-log.md)。只有公开资料时，可直接进入 05、06 做取舍和复核。
3. 用[决策模板](templates/case-report.md)写下建议、理由和验证方法。也可以把[竞品分析 Skill](skills/competitor-software-analysis/SKILL.md)交给支持它的 AI 助手。

### 我想在本地分析代码和资料

准备 Git 和 Python 3.10 或更高版本。以下命令在仓库根目录运行，默认使用本地文件，无需配置模型账号。

```sh
git clone https://github.com/AmberHan/software-analysis-lab.git
cd software-analysis-lab
python -m salab --help
python -m salab takeover . --lang zh
```

`.` 代表当前项目。换成自己的项目路径即可，例如 `python -m salab architecture "../my-app" --lang zh`。`takeover` 和 `architecture` 只盘点路径。要确认程序实际怎样运行，还需要阅读代码或运行相关测试。

<details>
<summary>功能预览 · 自动对比产品资料与源码语义分析</summary>

以下示例需要包含新命令和示例资料的开发版本。请先查看 `python -m salab --help`，仅运行当前版本列出的命令。

**自动对比产品资料**　把自己的产品放在第一位，作为对比基准。下面用两份随仓库提供的虚构产品说明生成对比表、证据编号和复核建议。

```sh
python -m salab compare Atlas=examples/compare/atlas.md Birch=examples/compare/birch.md --lang zh
```

换成自己的资料时，保留 `产品名=文件路径` 的格式。报告会区分“声称支持”“计划中”“明确不支持”和“未找到”等情况。资料中没写的功能需要另行确认。

**分析源码与变更影响**　下面的命令读取本仓库的 Python 源码，列出函数定义、调用位置和未解析的调用。第二条从 `render.cell` 反查可能受影响的调用方。

```sh
python -m salab semantic salab --lang zh
python -m salab semantic salab --focus render.cell --lang zh
```

静态分析不会运行目标项目，动态调用可能遗漏。分析 JavaScript 或 TypeScript 还需要 Node.js，并用 `--typescript` 指定可信的 `typescript.js` 文件路径。

</details>

### 我想把结论交给团队

用 `python -m salab init` 创建空白证据表。每条结论标为 **A 已证实**、**B 有依据的推断** 或 **C 待验证**。C 级需要写明下一步怎么验证。工具检查格式，证据是否充分由评审人判断。

先用[示例数据](examples/upstream/evidence.zh-CN.tsv)生成一份报告，再把输入换成自己填好的 `.salab/evidence.tsv`。

```sh
python -m salab report . --lang zh --evidence examples/upstream/evidence.zh-CN.tsv -o review.md
```

打开 `review.md` 查看结果。再次运行时请换一个新文件名，工具会保留已有文件。分享前请核对[资料授权与脱敏要求](docs/compliance-and-safety.md)。

## 分析案例

- [产品决策 · 筛选后的 CSV 应该导出哪些行？](cases/filtered-export.zh-CN.md)　从两次实际观察提炼按钮文案和验收条件。
- [代码分析 · 工作流成功，通知却没有送达](examples/upstream/README.zh-CN.md)　从候选文件追到回归测试，区分模拟结果与线上行为。
- [更多案例与练习](cases/README.md)

## 项目维护与贡献

项目接手指南、AI 编程规范、评审和回退模板已迁至 [Vibe Coding Standards](https://github.com/AmberHan/vibe-coding-standards/blob/main/README.zh-CN.md)。[按旧路径查找资料](docs/maintenance.md)。本仓继续维护分析工具和案例，并按[本仓维护流程](CONTRIBUTING.zh-CN.md#本仓维护流程)采用这些规范。

想参与开发，可以先读[模块导读](docs/modules.md)，从[路线图](ROADMAP.md)挑一项任务。维护者通过[每周上游检查](docs/upstream-sync.md)跟踪参考项目的变化，评估后再决定是否采用。

[贡献指南](CONTRIBUTING.zh-CN.md) · [更新记录](CHANGELOG.md) · [私下反馈](SECURITY.md) · [MIT 许可](LICENSE)
