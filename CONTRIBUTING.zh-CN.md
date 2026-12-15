# 贡献指南

[English](CONTRIBUTING.md) · [首页](README.zh-CN.md)

Issue、提交和 PR 都可以用中文或英文。

一般贡献者沿用自己的 Git 身份。调研回报按任务号写入[交接页](AGENTS.md)，先看[采用标准](docs/skill-evaluation.md)。

## 本仓维护流程

本仓遵循 [Vibe Coding Standards · 84a7575](https://github.com/AmberHan/vibe-coding-standards/tree/84a7575115d3990ad6b141003ef9c167ba627d4a)。通用规范和接手模板在[规范仓库](https://github.com/AmberHan/vibe-coding-standards/issues)更新。分析工具、案例、证据格式和本仓检查在这里维护。[迁移对照表](docs/maintenance.md)可按旧路径查询。

1. **动手前**　用[任务规格](https://github.com/AmberHan/vibe-coding-standards/blob/84a7575115d3990ad6b141003ef9c167ba627d4a/templates/task-spec.md)说明要解决的问题、保留行为、范围外事项、验收输入和回退条件。涉及多个模块时，先对照[模块导读](docs/modules.md)列出受影响的文件和调用方。
2. **改动时**　修复缺陷先复现并补回归用例。重构前记录同一输入下的输出、退出码和文件变化。同步更新受影响的中英文说明。
3. **评审时**　对照[合并清单](https://github.com/AmberHan/vibe-coding-standards/blob/84a7575115d3990ad6b141003ef9c167ba627d4a/templates/merge-gate.md)和[本仓 PR 模板](.github/PULL_REQUEST_TEMPLATE.md)核对差异、反例、实测结果和跳过原因。由评审人判断未测项是否影响验收。证据不足时标明待验证。
4. **合并后**　核对 [Validate](.github/workflows/validate.yml)。若出现兼容性问题，回退对应的独立提交并重放原用例。涉及格式变更时先确认旧数据仍可读取，保留原件。

例如，调整报告输出时，先用示例证据表生成报告，再尝试向同一路径写入新报告。预期第一次写出报告，第二次退出码为 2 且已有文件逐字节不变。[冒烟检查](tools/verify_salab.py)包含这个反例。

**规范升级**　比较[当前采用版本与上游的差异](https://github.com/AmberHan/vibe-coding-standards/compare/84a7575115d3990ad6b141003ef9c167ba627d4a...main)。有影响时单独提交适配，更新本页和英文版的版本链接与本地检查。规范仓库的更新不会自动改写本仓或影响离线运行。

## 选择一个小改动

- **案例**　使用虚构输入，给出一条观察、一个容易误判的推断和验证方法。参考 [CSV 练习](cases/filtered-export.zh-CN.md)。
- **提示词**　用同一份脱敏输入对比修改前后的输出，说明减少了哪种错误。
- **翻译**　中英文互相链接，保持证据等级、命令和文件名一致。新增指南时更新[资料索引](docs/README.md)。
- **工具**　修复问题时补回归测试。日常检查可离线运行，每周上游联网任务保持独立。

从 `main` 创建主题分支，只暂存本次要公开的文件。先读[使用边界](docs/compliance-and-safety.md)。请勿提交真实报告、软件样本、原始日志、凭据或第三方资产。

## 本地检查

在仓库根目录使用 Git 和 Python 3.10+，只依赖标准库。按环境把 `python` 换成 `python3`。检查器读取 Git 已跟踪路径下的工作区文件，新增文件请先暂存。

```sh
python tools/check_repo.py
python -m unittest discover -s tests
python tools/verify_salab.py
git diff --cached --check
git diff --cached
```

通用模板里的 `scripts/verify.sh` 在本仓由以上命令和 CI 代替。冒烟检查验证初始化、目录清单、中文报告和覆盖保护，产物保存在已忽略的 `.salab/` 下。

检查覆盖 Markdown 行内链接的本地路径、Skill 名称与描述、上游登记表。请手动预览中英文页面，外部链接和标题锚点需自行核对。修改 Shell 时用 Bash 或 Git Bash 运行[验证工作流](.github/workflows/validate.yml)中的语法检查。

## 提交与合并

采用 [Conventional Commits 1.0.0](https://www.conventionalcommits.org/zh-hans/v1.0.0/)。本项目标题格式为 `类型(范围): 摘要`，范围可省略。范围以小写英文字母或数字开头，还可包含 `._/-`。使用英文冒号，后面留一个空格。破坏性变更在冒号前加 `!`，在正文说明迁移方法。

```text
docs(cases): explain filtered CSV exports
fix(prompts): 补齐优化目标和基线占位符
ci: validate local Markdown links
```

可用类型有 `feat`、`fix`、`docs`、`style`、`refactor`、`perf`、`test`、`build`、`ci`、`chore`、`revert`。一次提交只解决一个问题，正文说明原因和验证方式。

单独检查标题可以运行以下命令。

```sh
python tools/check_title.py --title "docs(cases): 增加筛选导出示例"
```

本地提交检查可选。先运行 `git config --show-origin --get core.hooksPath`，同时检查已有钩子。如已有配置，请将 [commit-msg 脚本](.githooks/commit-msg)接入原有流程。没有使用其他钩子时，可执行 `git config --local core.hooksPath .githooks` 为当前仓库启用。用 `git config --local --unset core.hooksPath` 移除此设置。

PR 标题遵循同一规范。正文附改动前后示例、实际验证结果和跳过项。CI 检查 PR 标题，在推送到 main 后检查新增的非合并提交，允许 Git 自动生成的回退标题。合并前请整理 fixup 和 squash 提交。可提前运行 `python tools/check_title.py --since BASE_SHA`，将 BASE_SHA 替换为完整的 40 位基线提交号。

修改上游检查时运行 `bash tests/test_upstreams.sh`，离线验证分支选择和通知逻辑。修改 CLI 时请对比安装后的命令和源码目录中的 `python -m salab`。新贡献者可以查看[入门任务](ROADMAP.md)。
