# 自动源码分析与竞品对比 · Automated analysis

[中文命令行指南](cli.zh-CN.md) · [English CLI guide](cli.md) · [设计与来源 / Design notes](analysis-sources.md)

## 从一处改动追到测试

在仓库根目录使用 Python 3.10+。先看修改 `scan` 可能影响哪些调用方，再到调用行核对业务意图。

```sh
python -m salab semantic . --focus salab.inventory.scan --lang zh
python -m salab semantic . --json -o graph.json
```

在本仓库，`salab.prompt.compose` 会直接调用 `scan`。沿反向路径可以继续找到 `salab.prompt.run`。报告同时列出函数参数、分支与循环、返回、抛错和等待位置的计数。先复核受影响的入口和测试，再执行对应测试。调用方数量用于安排阅读顺序。

- 将 `.` 换成项目根目录或 Python 包的导入根目录，例如 `../my-app/src`。限定名相对于这次选的目录，重名时请使用完整名称。
- Python 通过语法树识别定义、局部名称、导入别名、相对导入和直接方法调用。反向遍历按最少跳数展示一条路径，完整候选边见 `calls`。动态分派、回调、重导出、条件绑定和外部库可能漏判或误判。
- 只读 UTF-8 源码。单个文件超过 1 MiB 会跳过，总读取预算 32 MiB。跳过项含语法错误和缺少编译器的 JS/TS 文件。未支持的语言不进入统计。没有可解析的源码会报错。
- 原有 `takeover`、`architecture` 和 `report` 仍只盘点路径和读取明确提供的证据，不自动读取源码。

### 可选的 JavaScript 与 TypeScript

需 Node.js 和可信的 TypeScript 编译器。以下 PowerShell 命令将编译器装到本机独立目录。安装需要联网。也可直接指定已安装的编译器。仅使用自己信任的工具路径，编译器文件会被执行。

```powershell
npm install --prefix "$HOME/.salab-ts" --ignore-scripts --no-save typescript@5.9.3
python -m salab semantic . --typescript "$HOME/.salab-ts/node_modules/typescript/lib/typescript.js" --lang zh
```

分析在内存中完成，只把已选择的 JS/TS 文件提供给编译器，不构建项目，不加载项目插件、依赖或 `tsconfig.json`。自定义路径别名等工程配置可能无法解析。检查报告中的跳过数量和未解析调用数。

## 一条命令生成竞品分析

```sh
python -m salab compare Atlas=examples/compare/atlas.md Birch=examples/compare/birch.md Cedar=examples/compare/cedar.html --lang zh --bundle .compare-demo
python -m salab verify .compare-demo
```

首项 Atlas 是基准。示例中的三个产品均为虚构。打开 `.compare-demo/report.md` 查看五项功能的对比。Atlas 明确不支持 CSV 导出，两个竞品资料均称支持，因此建议先评估补齐。Cedar 对离线模式的说法发生冲突，需对照版本。相同判断可在 `evidence.tsv` 按编号复核。`manifest.json` 用于交付完整性检查。重复运行请换新目录。

**换成自己的材料**　每个参数写成 `产品名=路径`。同一个产品可重复指定以汇总资料。支持 2 至 20 份 UTF-8 Markdown、纯文本和 HTML 文件，至少两个产品，每份不超过 1 MiB。截图需先转成可复核文字。

```sh
python -m salab compare Atlas=examples/compare/atlas.md Birch=examples/compare/birch.md --feature "会议提醒|meeting reminders" --feature "日程收藏|schedule bookmarks" --lang zh --json -o comparison.json
```

- 默认使用内置中英文同义词、功能列表、表格第一列和明确声明发现候选功能。长篇通用介绍建议用 `--feature` 限定最多 40 项，竖线分隔同义词，重复参数增加维度。
- 资料可换成明确指定的公开 HTTPS 产品说明页，另加 `--online`。只请求列出的直达页面。仅支持标准端口、无账号、无查询参数和片段的 URL。不跟随重定向、不登录、不执行网页脚本。若网络环境不允许直连，可保存授权正文后用本地文件。
- 规则按语句判断支持、不支持、计划中、仅提及、未找到、冲突。复杂否定、指代、套餐限制及多产品混排表格需要人工复核。网页引用按提取后的非空文本块编号，文本文件按原始行号。报告附归一化摘录和源文件 SHA-256。
- 每格生成一条证据。单一声明或不确定情况标 C，不同内容的多份一致声明可标 B，来源是否独立仍需复核。未实测不会自动给 A。报告按行动类型分组，同组优先展示更多竞品声明支持的项。上线优先级仍需结合需求、成本和真实操作决定。
- 结果用 `-o` 保存，默认 Markdown，`--json` 输出结构化数据。`--bundle` 与文件输出、JSON 互斥。命令不会覆盖旧文件。来源和摘录可能含私人资料，分享前请检查。

## English quick start

Use Python 3.10+ from the checkout. Run the commands above without `--lang zh` for English.

**Source code.** Run `python -m salab semantic . --focus salab.inventory.scan`. Review direct callers and transitive impact, then inspect definitions, call sites and control-flow counts. File names are relative to the selected root. Use a fully qualified symbol if names collide. Supply a trusted compiler with `--typescript` for JS/TS. Only the compiler runs, with a virtual source host. Project dependencies, plugins and configuration stay unloaded. Dynamic calls, re-exports and aliases can lead to missed or incorrect edges. Check skipped files and unresolved counts. UTF-8 sources only, 1 MiB per file and 32 MiB overall. Existing inventory commands still inspect paths only.

**Comparison.** The first named product is the baseline. Repeat a name for additional sources. Use 2–20 UTF-8 Markdown, text or HTML documents of up to 1 MiB each. For public HTTPS documents, opt in with `--online` and supply direct URLs without query strings, fragments or authentication. No redirects, automatic search or client-side rendering. Convert screenshots to reviewed text first. Omit `--feature` for discovery, or repeat it with quoted pipe-separated aliases for up to 40 dimensions.

Review the resulting matrix, ordered recommendations and evidence references. The fixture shows a potential CSV gap, a planned reminder feature and conflicting statements about offline mode. Citations use source lines or extracted HTML blocks. Matching claims in distinct snapshots can receive B. Other findings stay at C. Check source independence, editions and actual behavior before making decisions. Use `--json` for structured results, `-o` for a new file or `--bundle` for a new directory with a report, evidence log and manifest. Review paths and excerpts before sharing.
