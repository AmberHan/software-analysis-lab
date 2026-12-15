# 项目模块导读 · How salab works

[中文首页](../README.zh-CN.md) · [English home](../README.md) · [命令行指南](cli.zh-CN.md) · [CLI guide](cli.md)

接手一个项目时，先用 `takeover` 找到值得打开的文件。读过代码、跑过测试后，把观察结果写进证据表，再用 `report` 生成报告。需要别人复查时，把报告和证据一起打包。整个过程都可以在本地完成。

Use `takeover` to find files worth reading. Record what you actually checked, then use `report` to combine those notes with the project map. A recipient can verify the exported files without the original checkout.

```mermaid
flowchart TD
    P["本地目录 · Project"] --> I["目录扫描 · inventory"]
    I --> R["清单与报告 · render"]
    I --> Q["提示词 · prompt"]
    C["可选扩展 · prompt_profile"] --> Q
    T["人工记录 · TSV"] --> E["格式校验 · evidence"]
    E --> R
    R --> M["Markdown"]
    M --> B["可选交接包 · bundle"]
    E --> B
    B --> V["接收端校验 · verify"]
```

## 读代码时从哪里开始

从 [`__main__.py`](../salab/__main__.py) 的 `main()` 看命令如何分发。例如，`report --evidence` 先检查记录，再扫描目录，最后生成 Markdown。指定 `--bundle` 时，还会把同一批记录写进交接包。

| 模块 | 输入和输出 | 要改什么时看这里 |
| --- | --- | --- |
| [目录扫描](../salab/inventory.py) | `scan()` 根据文件名和目录结构统计文件，列出可能的入口、测试、工作流和工具线索。 | 漏掉某类测试、要排除构建目录，或要支持新的依赖清单。 |
| [证据表](../salab/evidence.py) | `init` 使用统一的五列表头。读取时检查编号、等级与必填项。C 级必须注明怎么验证。 | 调整表格规则。生成报告和接收端复核共用这套规则。 |
| [报告排版](../salab/render.py) | `takeover` 输出接手清单，`architecture` 展示目录分布，`report` 合并两者并附上可选记录。 | 修改中英文标题、表格、候选路径展示或待办项。 |
| [提示词组合](../salab/prompt.py) | `build` 按任务、工具线索、测试和工作流数量生成文本。`status` 解释哪些模块生效。 | 改变某条提示在什么情况下出现。命令本身不调用模型。 |
| [任务与扩展配置](../salab/prompt_profile.py) | 保存五种任务的基础提示，校验可选文本扩展。指定配置文件后可启用、停用或回退一次。 | 调整任务定义、扩展字段或回退逻辑。 |
| [离线交接](../salab/bundle.py) | 导出报告、可选证据表和文件清单。`verify` 核对文件列表、大小、SHA-256 和证据格式。 | 改交接包格式或接收端检查。校验通过只说明文件符合检查条件。 |

## 哪些判断仍要自己做

以[通知漏发案例](../examples/upstream/README.zh-CN.md)为例，扫描器能找到 [test_upstreams.sh](../tests/test_upstreams.sh)。要知道脚本能否正确报告失败，需要审阅并运行测试。即使本地模拟通过，线上任务权限仍要单独验证。[示例证据表](../examples/upstream/evidence.zh-CN.tsv)的 E02 和 E05 分别记录了这两件事。

接收方如果担心文件和清单被一起替换，可通过独立可信渠道取得清单摘要，再按[离线交接说明](cli.zh-CN.md#离线交接)核对。报告里的结论仍需人工复查。

## 命令行之外还有什么

- **工作方法**　[接手指南](../playbooks/project-takeover/README.md)讲第一周怎么推进。[产品分析提示词](../prompts/README.md)与[模板](../templates/case-report.md)帮助整理产品对比。两份 Agent Skill 分别用于[项目维护](../skills/project-takeover-maintenance/SKILL.md)和[竞品分析](../skills/competitor-software-analysis/SKILL.md)。这些材料可以单独使用。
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
| `report --bundle`, `verify` | [Bundles](../salab/bundle.py) pair Markdown and optional evidence with a manifest. Verification checks the files and TSV structure. Review claims separately and use a [trusted digest](cli.md#offline-handoffs) to check the manifest itself. |

The [playbooks and templates](README.md#getting-started) also work on their own. [CI](../.github/workflows/validate.yml) checks the repository and installed CLI. The separate [upstream workflow](../.github/workflows/upstream-check.yml) uses the network to report updates for human review. Local scans do not trigger it.
