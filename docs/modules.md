# 项目模块导读 · How salab works

[中文首页](../README.zh-CN.md) · [English home](../README.md) · [命令行指南](cli.zh-CN.md) · [CLI guide](cli.md)

分析一个代码仓库时，先用 `takeover` 找到值得打开的文件。读过代码、跑过测试后，把观察结果写进证据表，再用 `report` 生成报告。需要别人复查时，把报告和证据一起打包。整个过程都可以在本地完成。

For code analysis, use `takeover` to find files worth reading. Record what you actually checked, then use `report` to combine those notes with the project map. A recipient can verify the exported files without the original checkout.

```mermaid
flowchart TD
    P["本地目录 · Project"] --> I["目录扫描 · inventory"]
    I --> R["清单与报告 · render"]
    I --> Q["提示词 · prompt"]
    C["可选扩展 · prompt_profile"] --> Q
    U["本地更新 · update"] -->|--skill| Q
    T["人工记录 · TSV"] --> E["格式校验 · evidence"]
    E --> R
    R --> M["Markdown"]
    M --> B["可选交接包 · bundle"]
    E --> B
    B --> V["接收端校验 · verify"]
```

## 自动分析 · Analysis paths

- `package` 在本地读取[安装包信息](packages.md)。[归档统计](../salab/packages.py)、[Android 清单](../salab/android_manifest.py)和 [Windows 版本信息](../salab/windows_metadata.py)分别处理各平台的发布字段，无需启动应用。

- `semantic` 复用目录筛选。由 [Python 解析器](../salab/python_graph.py)或[可选 JS/TS 编译器桥接程序](../salab/typescript.cjs)抽取定义、控制流和调用位置，再由[图遍历](../salab/semantic.py)定位受影响的调用方。
- `compare` 只读取[显式指定的材料](../salab/product_sources.py)，经[维度提取与声明分类](../salab/features.py)生成[决策矩阵和五列证据](../salab/compare.py)，可接入原有交接包校验流程。

See [automated analysis](automatic-analysis.md) for the source graph, product evidence pipeline and limitations. Both paths are separate from the inventory commands.

## 读代码时从哪里开始

从 [`__main__.py`](../salab/__main__.py) 的 `main()` 看命令如何分发。例如，`report --evidence` 先检查记录，再扫描目录，最后生成 Markdown。指定 `--bundle` 时，还会把同一批记录写进交接包。

| 模块 | 输入和输出 | 要改什么时看这里 |
| --- | --- | --- |
| [目录扫描](../salab/inventory.py) | `scan()` 根据文件名和目录结构统计文件，列出可能的入口、测试、工作流和工具线索。 | 漏掉某类测试、要排除构建目录，或要支持新的依赖清单。 |
| [证据表](../salab/evidence.py) | `init` 使用统一的五列表头。读取时检查编号、等级与必填项。C 级必须注明怎么验证。 | 调整表格规则。生成报告和接收端复核共用这套规则。 |
| [报告排版](../salab/render.py) | `takeover` 输出接手清单，`architecture` 展示目录分布，`report` 合并两者并附上可选记录。 | 修改中英文标题、表格、候选路径展示或待办项。 |
| [提示词组合](../salab/prompt.py) | `build` 按任务、工具线索、测试和工作流数量生成文本。`status` 解释哪些模块生效。 | 改变某条提示在什么情况下出现。命令本身不调用模型。 |
| [任务与扩展配置](../salab/prompt_profile.py) | 保存五种任务的基础提示，校验可选文本扩展。指定配置文件后可启用、停用或回退一次。 | 调整任务定义、扩展字段或回退逻辑。 |
| [本地更新](../salab/update.py) | 预览并同步订阅，离线校验或回退。提示词通过 `--skill` 选用本地文本。 | [来源和版本](../salab/skill_sources.py)与[快照管理](../salab/skill_store.py)。 |
| [技能库](../salab/skills.py) | 竞品和安装包任务离线匹配，询问后仅下载获准的文本。 | [按需缓存](../salab/skill_cache.py)单独维护固定提交和 SHA-256。发布指南后再更新固定值，运行 `tests/test_skills.py`。 |
| [离线交接](../salab/bundle.py) | 导出报告、可选证据表和文件清单。`verify` 核对文件列表、大小、SHA-256 和证据格式。 | 改交接包格式或接收端检查。校验通过只说明文件符合检查条件。 |

## 哪些判断仍要自己做

以[通知漏发案例](../examples/upstream/README.zh-CN.md)为例，扫描器能找到 [test_upstreams.sh](../tests/test_upstreams.sh)。要知道脚本能否正确报告失败，需要审阅并运行测试。即使本地模拟通过，线上任务权限仍要单独验证。[示例证据表](../examples/upstream/evidence.zh-CN.tsv)的 E02 和 E05 分别记录了这两件事。

接收方如果担心文件和清单被一起替换，可通过独立可信渠道取得清单摘要，再按[离线交接说明](cli.zh-CN.md#离线交接)核对。报告里的结论仍需人工复查。

## 命令行之外还有什么

- **产品分析**　[分步提示词](../prompts/README.md)和[竞品分析 Skill](../skills/competitor-software-analysis/SKILL.md)用于整理观察。用[决策模板](../templates/case-report.md)说明用户价值、取舍和验收条件。项目维护规范见[迁移说明](maintenance.md)。
- **示例与回归**　[案例](../cases/README.md)展示交付结果。[验证脚本](../tools/verify_salab.py)在 `.salab` 下保留一次本地试跑的输出。[自动检查](../.github/workflows/validate.yml)负责文档、提交标题、测试及安装验证。
- **上游跟踪**　[每周任务](../.github/workflows/upstream-check.yml)按[登记表](../registry/upstreams.tsv)查询公开仓库，发现更新时尝试创建提醒。它支持手动触发，需要联网，和本地扫描分开运行。是否采用更新由维护者[另行评估](skill-evaluation.md)。

## English guide for contributors

Start at [`main()`](../salab/__main__.py). Follow the command you want to change.

| Command | Where the behavior lives |
| --- | --- |
| `takeover`, `architecture` | [Inventory](../salab/inventory.py) classifies paths. [Rendering](../salab/render.py) turns the results into a checklist or map. A matching test file tells you where to look. Run the test separately to learn its result. |
| `init`, `report` | [Evidence](../salab/evidence.py) defines the TSV columns and validates each row. The reviewer supplies the grades. [Rendering](../salab/render.py) combines those rows with the inventory. |
| `prompt build`, `prompt status` | [Prompt composition](../salab/prompt.py) selects text using the task, tool labels and counts. It never contacts a model. |
| `prompt enable`, `disable`, `rollback` | [Profiles](../salab/prompt_profile.py) define task text, validate optional extensions and keep one undo snapshot. |
| `update` | [Local updates](../salab/update.py) check and sync selected sources. [Snapshots](../salab/skill_store.py) support offline verification and rollback. Use `prompt build --skill` to include text. |
| `skill` | [Recommendations](../salab/skills.py) match tasks offline. The [cache](../salab/skill_cache.py) pins a published commit and SHA-256 values separately from subscriptions. Refresh pins after publishing guides and check `tests/test_skills.py`. |
| `report --bundle`, `verify` | [Bundles](../salab/bundle.py) pair Markdown and optional evidence with a manifest. Verification checks the files and TSV structure. Review claims separately and use a [trusted digest](cli.md#offline-handoffs) to check the manifest itself. |

The [analysis prompts and templates](README.md#from-observation-to-decision) also work on their own. [CI](../.github/workflows/validate.yml) checks the repository and installed CLI. The separate [upstream workflow](../.github/workflows/upstream-check.yml) uses the network to report updates for human review. Local scans do not trigger it.
