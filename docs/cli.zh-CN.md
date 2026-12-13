# salab 命令行指南

[English](cli.md) · [首页](../README.zh-CN.md) · [报告示例](../examples/upstream/report.zh-CN.md)

## 直接运行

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

## 使用边界

地图依据文件名和后缀生成。候选入口、工具线索和测试路径都需要确认。工具不推断调用关系或测试成败。每类候选列表最多列出十条路径。统计基于工作目录，包含未跟踪文件，不读取 Git 忽略规则。会跳过除 `.github` 外的隐藏项、目录树内的链接和[常见构建、依赖及样本目录](../salab/inventory.py)。文件和目录名称可能含有私有信息，分享前请检查。
