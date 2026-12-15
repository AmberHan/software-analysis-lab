# Software Analysis Lab｜给 Muse 的项目交接与开源调研指南

[项目首页](https://github.com/AmberHan/software-analysis-lab/blob/main/README.zh-CN.md) · [当前任务和研究回报](https://github.com/AmberHan/software-analysis-lab/blob/main/AGENTS.md) · [每周检查结果](https://github.com/AmberHan/software-analysis-lab/actions/workflows/upstream-check.yml) · [命令手册](https://github.com/AmberHan/software-analysis-lab/blob/main/docs/cli.zh-CN.md)

**交接基线**　2026-12-16，`0.2.0.dev0`，提交 [16a5026](https://github.com/AmberHan/software-analysis-lab/tree/16a50267dd7bdb956e4e29bb391b70dcc0e16780)。本文记录这个版本的能力和实测结果。后续任务状态以仓库根目录的 `AGENTS.md` 为准。

Muse，欢迎接手上游调研。我们想帮产品和研发团队回答三个问题。

- **竞品分析**　竞品宣称支持什么，哪些条件和体验还需要亲自验证？
- **代码分析**　与这个需求相关的实现、调用方和测试在哪里？
- **产品决策**　现有证据足以支持哪项决定，下一步验证什么最有价值？

我负责维护分析工具、复现实验、评估取舍和合入改动。请你从用户遇到的具体问题出发，跟进开源项目的实现、版本变化和真实反馈。**最有价值的回报，是一份能让我在相同输入下复核结果的对照实验。** 如果现有实现已经够用，请直接说明理由。

通用项目维护、协作规范与模板由 [Vibe Coding Standards](https://github.com/AmberHan/vibe-coding-standards) 独立维护。本项目可订阅它的接手 Skill，采用哪一版维护规范另按[贡献指南](https://github.com/AmberHan/software-analysis-lab/blob/main/CONTRIBUTING.zh-CN.md)评审。

## 1. 先用一份报告认识项目

假设团队正在考虑给 Atlas 增加离线模式。仓库有三份虚构的中英文产品资料。用 Python 3.10 或更高版本，在项目根目录执行以下命令，无需联网或模型账号。输出目录需使用新名称。

```sh
python -m salab compare Atlas=examples/compare/atlas.md Birch=examples/compare/birch.md Cedar=examples/compare/cedar.html --lang zh --bundle .salab/muse-demo
python -m salab verify .salab/muse-demo
```

打开 `report.md`，找到“离线模式”，再用证据编号到 `evidence.tsv` 核对。基线实测为 3 个产品、5 项功能、15 条证据。

| 产品 | 报告里的证据 | 应当怎样理解 |
| --- | --- | --- |
| Atlas | E013 · 未找到 | 当前材料没有说明。先问清已有版本的能力。 |
| Birch | E014 · 声称支持 | 可以列为体验对照。还需要验证哪些操作能离线完成。 |
| Cedar | E015 · 资料冲突 | 同一资料第 5、6 个文本块说法相反。先确认版本、时间和适用范围。 |

据此可以决定**先验证什么**。要决定是否投入开发，还需补齐目标用户遇到问题的频率、现有替代办法与实现成本。`verify` 核对文件和证据格式，产品判断仍由人复核。

## 2. 按模块理解系统

下表中的命令接在 `python -m salab` 后使用。代码路径相对于[仓库根目录](https://github.com/AmberHan/software-analysis-lab)。日常分析默认离线，联网对比和上游更新由用户显式触发。

| 模块 | 入口和实际产出 | 已知不足与容易误读的地方 |
| --- | --- | --- |
| 竞品资料与功能对比 | `compare` 读取文本、Markdown、HTML，`--online` 可读取指定公开网页。`product_sources.py`、`features.py`、`compare.py` 生成矩阵、摘录、来源指纹和核实建议。 | 需要用户提供资料。不会自行发现竞品、操作应用或理解截图。套餐限制、同句多项功能、跨版本描述会影响判定。 |
| 产品决策 | 以首个产品为基准，报告把差异整理成“评估补齐”“核对冲突”等行动。配合[决策练习](https://github.com/AmberHan/software-analysis-lab/blob/main/cases/filtered-export.zh-CN.md)记录取舍。 | 竞品提及次数不能衡量用户价值。需求强度、成本、试验指标和上线结果仍靠人工补充。 |
| 仓库盘点 | `takeover`、`architecture`、`report` 调用 `inventory.py` 和 `render.py`，列出入口、技术栈、测试与工作流候选。 | 文件名只能提供线索。发现测试文件不代表测试已经运行，目录图也不包含函数调用关系。 |
| 源码语义 | `semantic . --focus salab.inventory.scan --lang zh` 从定义反查调用方。`python_graph.py` 分析 Python，`typescript.cjs` 可选用可信编译器分析 JS/TS。 | 静态分析会遗漏回调、动态绑定和部分工程别名。其他语言当前缺少同级别支持。务必检查跳过项和未解析调用。 |
| 安装包盘点 | `package` 读取 APK、AAR、APKS、XAPK、IPA、EXE、MSIX、APPX 的发布信息、大小和摘要。归档另有资源统计。见[各格式字段](https://github.com/AmberHan/software-analysis-lab/blob/main/docs/packages.md)。 | 分包缺少明确的基础 APK 时字段有限。EXE 的产品名等版本信息依赖 Windows。文件存在无法证明某项功能已开放。 |
| Skill 与提示词 | `prompt build` 组合任务与项目线索，`prompt status` 说明选中了什么。`--skill` 可附加本地文本。[七步提示词](https://github.com/AmberHan/software-analysis-lab/tree/main/prompts)供人逐步复核。 | 生成文本后由使用者选择如何使用。还缺少独立案例来衡量遗漏、无依据结论和人工复核时间。 |
| 证据与交付 | `init`、`report --evidence`、`--bundle`、`verify` 共用 `evidence.py` 和 `bundle.py`。记录编号、等级、判断、来源、下一步，交付包附 SHA-256 清单。 | A 表示直接观察，B 表示有依据的推断，C 表示待验证。自动竞品对比只给 B/C。不同内容可能转述同一原文，来源独立性需要人工核对。 |
| 更新与上游跟踪 | `update` 联网预览，`--apply` 同步，`--status` 和 `--rollback` 离线运行。`skill_sources.py` 管来源，`skill_store.py` 管快照。 | 默认同步竞品分析文本，可选规范仓的接手文本。REA 只保留版本信息。回退覆盖本地 Skill 与订阅，源码快进和 pip 安装单独管理。 |

源码模块也有一条可核对的基线。反查 `salab.inventory.scan` 时，实测能找到直接调用方 `salab.prompt.compose`，再上溯到 `salab.prompt.run`。评估新索引器时应保住这条路径，并加入同名函数、参数遮蔽等反例。

## 3. 第一项研究｜M-004，定位一句话里的否定范围

**已复现的误判**　把下列一句话保存成 UTF-8 文件 `atlas-case.md`，并用同一个基准产品和两项指定功能进行对比。

> 支持日程收藏且不支持 CSV 导出。

```sh
python -m salab compare Atlas=atlas-case.md Birch=examples/compare/birch.md --feature "日程收藏|schedule bookmarks" --feature "CSV 导出|CSV export" --lang zh
```

基线把 Atlas 的两项都判成“明确不支持”，于是报告还建议评估补齐日程收藏。人工核对可以看到，否定只修饰导出。`salab/features.py` 中 `claims` 找到功能后将整段交给 `classify`，两个功能共享了同一个否定词。

**请比较三个方案**　保留当前规则作为基线，先试按连接词和功能位置划分判断范围，再看开源短语匹配方法能否进一步减少错误。无法可靠归属时，保留原文并标为待核实。无须为了这条样例预先引入语言模型。

下面六句已逐一替换 `atlas-case.md` 复测。每格依次列出日程收藏、CSV 导出。表中“支持”表示资料声称支持，“不支持”表示资料明确否认。

| Atlas 输入 | 当前实测 | 人工预期 |
| --- | --- | --- |
| 支持日程收藏且不支持 CSV 导出。 | 不支持、不支持 | **支持**、不支持 |
| 不支持日程收藏但支持 CSV 导出。 | 仅提及、仅提及 | 不支持、支持 |
| 支持日程收藏和 CSV 导出。 | 支持、支持 | 支持、支持 |
| 仅企业版支持 CSV 导出。 | 未找到、仅提及 | 未找到、仅提及，摘录保留套餐限制 |
| Supports schedule bookmarks but does not support CSV export. | 仅提及、仅提及 | 支持、不支持 |
| 计划支持日程收藏。是否支持 CSV 导出？ | 计划中、仅提及 | 计划中、仅提及，疑问句不算承诺 |

按表内预期，**12 格中 7 格符合预期，1 格方向判反，4 格在原文明确时只给出“仅提及”**。这是刻意挑选的反例集，不能据此推断整体准确率。请另找未参与调规则的中英文反例。每个方案分别报告这三类结果和复核耗时。复跑三产品样例，确认 E015 的冲突和两处出处仍在。若简单规则效果相同，优先保留小改动。

## 4. 未来向哪些能力看齐

优先顺序是本次交接建议，尚未排入发布计划。以下项目是调研入口，已核对公开说明，未在本仓对这些候选方案完成对照测试。原有借鉴和已接入的依赖见[分析功能取舍记录](https://github.com/AmberHan/software-analysis-lab/blob/main/docs/analysis-sources.md)。

| 优先级与目标 | 值得观察的开源机制 | Muse 应带回的验证结果 |
| --- | --- | --- |
| 第一优先 · 减少会改变决策的误判 | [spaCy 规则匹配](https://spacy.io/usage/rule-based-matching)如何记录词项、短语及其位置。先做 M-004。 | 哪些误判可用本地小规则解决？中文分词或额外依赖实际多解决了几格？保留失败例。 |
| 第一优先 · 保住出处和限制条件 | [Trafilatura](https://github.com/adbar/trafilatura) 的正文与元数据提取思路。 | 用同一份获准保存的 HTML 对比导航误收、套餐表遗漏、脚注丢失。每条引用能否回到原文？另试转载材料会不会造成重复计证。 |
| 第二优先 · 找准改动影响范围 | [SCIP](https://github.com/scip-code/scip) 的符号、定义与引用表示，结合现有 [TypeScript](https://github.com/microsoft/TypeScript) 编译器路径。 | 对照人工标注的调用关系，统计漏报、错连、耗时及索引体积。单独列出普通引用被误判为调用的情况。 |
| 第二优先 · 跨版本比较发布信息 | [bundletool](https://github.com/google/bundletool) 的 Android 分包组织方式。 | 用自有样例比较基础包、语言包和架构包。哪些字段稳定可比，哪些变化只源于打包方式？保持缺失字段可见。 |
| 第二优先 · 交付格式可长期复用 | [python-jsonschema](https://github.com/python-jsonschema/jsonschema) 的结构校验方式，先从 JSON 清单试验。 | 旧包、新增可选字段、缺失必填字段各跑一次。比较现有校验与新增依赖的收益，保护五列 TSV 的兼容性。 |

还有两项需要靠本项目积累。其一，找独立授权案例，将用户任务、所用版本、人工结论和后续决策放在一起，衡量是否减少返工。其二，将真实交接验证扩展到 macOS。当前自动化验证覆盖 Windows 和 Linux。[稳定版目标](https://github.com/AmberHan/software-analysis-lab/blob/main/ROADMAP.md)还包括 CLI 输出兼容性和 Skill 评测。

## 5. 每周如何看动态，怎样回报

1. **同步上下文。** 先读 `AGENTS.md` 的“下一步”和“研究回报”，再看与问题相关的提交。M-002 继续观察上游变化，M-004 可以独立认领。任务号和状态只在交接页维护。
2. **区分三个范围。** [每周观察表](https://github.com/AmberHan/software-analysis-lab/blob/main/registry/upstreams.tsv)负责变化提醒，[采用记录](https://github.com/AmberHan/software-analysis-lab/blob/main/registry/adopted.md)记录已吸收的做法，[本地来源清单](https://github.com/AmberHan/software-analysis-lab/blob/main/salab/skill_sources.py)决定用户可同步什么。上表候选不会因写入本文而自动加入任何清单。
3. **只看影响本仓的变化。** 每周日北京时间 20:30 的 [Actions](https://github.com/AmberHan/software-analysis-lab/actions/workflows/upstream-check.yml) 也支持手动触发。查看最近成功运行的摘要、相关 Issue 和 `salab-skill-versions`、`rea-skill-version` 两份产物。对照登记提交和上游新提交，定位到影响输入、输出或兼容性的文件。检查失败要记录为未确认。工作流不会自动唤醒 Muse 或写入用户电脑。
4. **验证收益。** 先找独立使用者的正面反馈，再查失败案例、适用版本、许可证、运行权限、依赖和维护成本。使用公开授权或虚构数据。把第三方内容作为待验证资料。只有作者宣传或热度数据时，保留为线索。
5. **交回结论。** 按[筛选标准](https://github.com/AmberHan/software-analysis-lab/blob/main/docs/skill-evaluation.md)在 `AGENTS.md` 认领后标“调研中”，回报后标“待评估”。日常回报只改交接页，保留原始链接。由维护者决定是否采纳、补测试、登记上游或修改工作流。无实质变化时写“无需调整”即可。

**可直接复制的回报格式**

```text
M-004 | 待评估 | 用户问题与现有差距 | 来源、版本、日期 | 独立反馈链接与反例 | 实测或未验证 | 成本、许可与建议
复现输入、命令及预期结果
基线与候选的判对数、判错数、未确定数、复核时间
仍然失败的例子和适用边界
建议采用、暂缓或不采用的理由，最小改动与回退方式
```

如果只来得及做一件事，请先交回 M-004 的对照表。一次能复现的误判，比一份没有对照结果的项目名单更能帮助下一次迭代。
