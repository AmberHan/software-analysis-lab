# salab 命令行指南

[English](cli.md) · [首页](../README.zh-CN.md) · [报告示例](../examples/upstream/report.zh-CN.md)

[自动分析指南](automatic-analysis.md)介绍 `semantic` 源码分析和 `compare` 竞品对比。两者均支持 `--json`。对比网页需明确使用 `compare --online`。[本地更新](#本地更新)单独访问 GitHub，分析命令不会自动检查更新。

## 直接运行

只有安装包时，运行 `python -m salab package "demo.apk" --lang zh` 查看基本信息。支持 APK、AAR、APKS、XAPK、IPA、EXE、MSIX、APPX。见[安装包分析与交接](packages.md)。

需要 Python 3.10 或更高版本。在本仓库根目录执行以下命令，无需安装依赖、联网或配置 AI 账号。

```sh
python -m salab --version
python -m salab takeover . --lang zh
python -m salab architecture . --lang zh
python -m salab report . --lang zh --evidence examples/upstream/evidence.zh-CN.tsv
```

分析其他项目时，把点号换成项目路径。带空格的路径加引号。扫描器不会运行目标项目的代码。

## 安装命令

在虚拟环境中进入本仓库，执行 `python -m pip install .`。安装时 pip 可能下载构建依赖。完成后切换到其他目录，用 `salab --version` 确认安装。运行时仅使用标准库。可用 `python -m pip uninstall software-analysis-lab` 卸载。

| 命令 | 结果 |
| --- | --- |
| `salab init` | 创建空白的 `.salab/evidence.tsv`，也可在 init 后指定其他目录。 |
| `salab takeover . --lang zh` | 候选入口、测试、工作流及首次改动清单 |
| `salab architecture . --lang zh` | 顶层文件统计、源码后缀、清单文件和候选入口 |
| `salab report . --lang zh` | 汇总目录地图、接手清单，可附评审人提供的证据 |

三个盘点命令都接受 `--lang en`（默认）、`--lang zh` 和 `--out 新文件.md`。默认打印到终端。写入文件时使用 UTF-8，拒绝覆盖已有文件，父目录需已存在。

## 按需技能库

`compare` 和 `package` 输出普通报告后，交互终端会询问是否下载缺失的可选指南。输入 `y`、`yes` 或“是”才下载。回车、拒绝或下载失败均保留报告。重定向时只在标准错误显示提示，不读取输入。`--json`、`--out`、`--bundle` 或 `--no-skill-hints` 会关闭提醒。

```sh
python -m salab skill list --lang zh
python -m salab skill search android --lang zh
python -m salab skill recommend apk --lang zh --json
python -m salab skill status --lang zh
python -m salab prompt build . --task compare --lang zh
```

AI 助手可按任务查询 `recommend compare` 或 `recommend package`。只在确实需要且返回 `question` 时问一次。竞品提示词会根据目录中可见的安装包后缀优先推荐专项指南，文件名和样本内容不会进入询问。后缀仅作线索。提示词不调用模型、不联网。`--no-skill-hints` 可关闭建议。

确认后，显式执行 `fetch` 会立即联网下载一项，不再二次询问。以下以安装包为例，普通竞品复核可换成 `competitor-software-analysis`。

```sh
python -m salab skill fetch package-evidence
python -m salab skill show package-evidence
python -m salab prompt build . --task compare --lang zh --skill package-evidence
python -m salab skill remove package-evidence
```

从各来源固定提交下载 `SKILL.md`、`LICENSE` 和适用的 `NOTICE` 到 `~/.salab/updates/on-demand/<提交>/<名称>/`，下载和读取时核对 SHA-256。不会上传样本、执行脚本或改动全局 Skill。仅指定 `--skill` 才把正文加入提示词。各命令可沿用相同的 `--home 路径`。已有订阅优先复用。`remove` 仅移除当前固定版本的按需副本，订阅及其回退点保持原样。校验失败时 `status` 返回 2，请先备份检查或换用新的 `--home`。

逆向指南均已开放，使用 `skill recommend reverse --lang zh` 查询，用户同意后按返回的名称执行 `skill fetch reverse-engineering`。`compare`、`package` 和 `prompt build/status` 可用 `--need` 指定下表任务或技能名，替换默认建议。`--skill` 仍须给出技能名。

| 任务 | 指南 | 来源 |
| --- | --- | --- |
| `reverse`、`artifact` | `reverse-engineering`、`rea` | 上游逆向工作流和 REA |
| `native`、`static`、`runtime` | `zword`、`ghidra-mcp`、`frida-mcp` | 本仓编写的工具指南 |
| `web`、`architecture`、`cli` | `chrome-devtools-mcp`、`archify`、`cli-anything` | 上游 Chrome DevTools、Archify 和 CLI Hub 入口 |

仅缓存指南正文和许可文件。上游配套手册、脚本、引擎和 MCP 不会自动安装。`PATH +` 表示找到相关命令，`-` 表示未找到。它不验证版本、授权或 MCP 连接。外部引擎需独立配置。详见[候选清单](../registry/candidates.md)。

## 本地更新

第一次使用旧版源码时，在干净的 `main` 上先执行 `git pull --ff-only origin main`。以下示例在仓库目录运行。已安装新版命令的用户可以在其他目录把 `python -m salab` 换成 `salab`。

```sh
python -m salab update                 # 联网预览，不改文件
python -m salab update --apply         # 首次安装，以后同步已选来源
python -m salab update --status        # 离线查看版本、保存目录并校验文件
python -m salab prompt build . --task compare --lang zh --skill competitor-software-analysis
```

默认只下载本项目的竞品分析 Skill。用 `--include` 选入其他来源，`--apply` 后记住选择。以后只需 `update --apply`。要预览全部来源可用 `update --all`。所有更新命令都支持 `--json`，可查看本地和上游的完整提交号及文件路径。

| 可选来源 | 同步范围 |
| --- | --- |
| `project-takeover-maintenance` | [Vibe Coding Standards](https://github.com/AmberHan/vibe-coding-standards) 独立维护的接手 Skill 文本与许可证。不会改写规范仓库或本项目采用的规范版本。 |
| `rea-version` | 仅保存 REA 版本信息，供对照。不下载 Skill 正文或工具。 |

```sh
python -m salab update --include project-takeover-maintenance --apply
python -m salab prompt status . --task takeover --lang zh --skill project-takeover-maintenance
python -m salab update --remove project-takeover-maintenance --apply
python -m salab update --rollback       # 离线恢复上次变更前的文件与订阅
```

文件在 `~/.salab/updates/current/`。文本来源只保存 `skills/<名称>/SKILL.md` 与 `LICENSE`，正文中的相对指南链接指向对应提交。已有个人 Skill 目录保持原样。用 `--home 路径` 另选更新目录时，`prompt build/status` 也要传同一路径。只有指定 `--skill` 才会把文本放进提示词，请先审阅。命令不执行上游脚本，也不会自动启用个人扩展。

更新会校验下载内容和本地摘要。网络异常、校验失败或受管文件有改动时，保留当前 Skill。先备份个人修改，或用新的 `--home` 重试。无内容变化时保留回退点。首次安装前没有快照，历史副本保存在 `history/`。

**同时更新项目源码**　在官方仓库干净的 `main` 上运行 `python -m salab update --project --apply`，只允许快进。去掉 `--apply` 可预览提交号。Git 更新与 Skill 切换分开完成，`--rollback` 只恢复 Skill。通过 pip 安装的命令需要在更新后的仓库中重新运行 `python -m pip install .`。

## 加入证据

先运行 `salab init`，在文本编辑器里填写 TSV，再执行 `salab report . --lang zh --evidence .salab/evidence.tsv --out .salab/report.md`。可参照[示例证据表](../examples/upstream/evidence.zh-CN.tsv)。每行保留五列，用制表符分隔。

| 字段 | 说明 |
| --- | --- |
| id | 唯一编号，可用英文字母、数字、短横线或下划线 |
| grade | A 已证实，B 强推断，C 待验证 |
| claim | 一条可复核的结论 |
| source | 脱敏后的依据或观察记录 |
| next_check | C 级必填。A、B 级留空时仍要保留最后一个制表符。 |

用[筛选导出案例](../cases/filtered-export.zh-CN.md)试填时，`claim` 写「首次导出仅含 11 和 13」，`source` 写「E01 和 E02，仅观察首次导出，未测分页」，`next_check` 写「跨页筛选后核对全部 ID」。只给已观察到的结果标 A。

工具校验格式并展示你填写的等级。证据是否充分需要人工判断。切换语言只影响标题和提示，原始证据会保留。

## 离线交接

发送方用 `--bundle` 新建一个目录，接收方只需这份目录和支持 `verify` 的 salab，无需原项目。以下示例使用公开证据。

```sh
python -m salab report . --lang zh --evidence examples/upstream/evidence.zh-CN.tsv --bundle .handoff
python -m salab verify .handoff
```

目录内有 `report.md` 和 `manifest.json`。只有显式提供 `--evidence` 才会写入 `evidence.tsv`，内容来自生成报告时校验过的五列数据，空白和引号可能被规范化。工具不会打包源码、自动收集本地配置或自动脱敏。分享前检查路径和证据内容。`.handoff` 是隐藏目录，传输时请包含整个目录。

清单格式版本 1 记录 salab 版本、报告语言和各文件的字节数与 SHA-256。导出时会打印清单本身的 SHA-256。若通过独立可信渠道拿到该值，运行 `python -m salab verify .handoff --sha256 预期的64位摘要`。普通校验无法识别文件和清单被一起替换，也无法判断结论真假。

校验通过返回 0。文件缺失、多余、链接、摘要不符或证据格式无效时返回 2。保留上一份通过校验的目录，失败时请发送方换新目录重新导出。`--bundle` 与 `-o` 互斥，父目录须已存在，目标目录须不存在。只需要 Markdown 时沿用 `-o`。

## 按任务组合提示词

运行 `python -m salab prompt build . --task fix --lang zh` 预览 Markdown。可选任务有项目接手 `takeover`（默认）、竞品对比 `compare`、缺陷修复 `fix`、重构 `refactor` 和材料合规复核 `review`。生成器根据清单类型、候选测试和工作流选择检查项，保留授权范围和 A/B/C 证据要求。它不会向模型发送内容或运行目标代码。

以下示例在本仓根目录运行。先审阅 `examples/python-handoff.json`，为试用选择新的本地配置文件。

```sh
python -m salab prompt enable examples/python-handoff.json --profile .salab/prompts.json
python -m salab prompt status . --lang zh --profile .salab/prompts.json
python -m salab prompt build . --lang zh --profile .salab/prompts.json
python -m salab prompt disable python-handoff --profile .salab/prompts.json
python -m salab prompt rollback --profile .salab/prompts.json
```

`status` 展示模块、扩展版本、生效或跳过原因、扩展配置摘要和回退状态。示例最后一步撤销停用。仅保留上次变更前的快照，重复启用相同内容不会覆盖该快照。省略 `--profile` 时只用内置模块。请将配置放在自己管理的目录，避免并发修改。

自定义扩展可复制示例。用小写字母开头的 `id` 标识模块，`version` 为三段数字。任务必须匹配 `tasks` 中至少一项，`tools` 留空数组表示不限，否则需匹配至少一个[工具标签](../salab/inventory.py)。`zh` 和 `en` 各填 1 至 4096 个字符。扩展只提供文本，启用时保存副本，更新同一编号需再次启用。SHA-256 帮助发现意外改动，扩展内容的可信度仍需人工判断。

## 使用边界

地图依据文件名和后缀生成。候选入口、工具线索和测试路径都需要确认。路径盘点命令不推断调用关系或测试成败。每类候选列表最多列出十条路径。统计基于工作目录，包含未跟踪文件，不读取 Git 忽略规则。会跳过除 `.github` 外的隐藏项、目录树内的链接和[常见构建、依赖及样本目录](../salab/inventory.py)。文件和目录名称可能含有私有信息，分享前请检查。
