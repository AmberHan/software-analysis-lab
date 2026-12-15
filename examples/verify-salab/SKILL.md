---
name: verify-salab
description: Verify the salab CLI from a clean checkout after a report, inventory or evidence-format change. 在干净副本中验证 salab 命令行及证据报告。
---

# Verify salab · 本仓验证试用版

[Template / 模板](https://github.com/AmberHan/vibe-coding-standards/blob/main/templates/verify-skill.md) · [CLI](../../docs/cli.md) · [中文指南](../../docs/cli.zh-CN.md)

## 预检 / Preflight

在包含 `pyproject.toml` 的干净源码根目录运行。使用 Python 3.10+，无需联网。记录提交号或归档版本。找不到模块或版本不符时停止。

Run from a clean source root with Python 3.10+. Record the revision or archive version. Stop if the CLI is unavailable or its version differs from the checkout.

```sh
python --version
python -m salab --version
python tools/verify_salab.py
```

## 四条路径 / Four journeys

| 目标 / Goal | 检查 / Observation | 证据 / Artifact |
| --- | --- | --- |
| 初始化 / Initialize | Exact five-column header / 五列表头 | evidence.tsv |
| 接手 / Handoff | CLI entry and a test candidate / 入口及测试候选 | takeover.md |
| 中文报告 / Chinese report | All five example IDs and the C-grade next check / 五条编号及 C 级验证方法 | report.md |
| 保护已有结果 / Preserve existing work | A second write exits 2 and preserves the original bytes / 重写被拒绝且原文不变 | results.txt |

## 证据与清理 / Evidence and cleanup

命令返回 0 且四项均通过才算成功。每次使用新的 `.salab/verify-*` 目录，输出路径见终端。失败时保留已有结果，记录最后一条命令。无需清理服务或删除报告。

Require exit 0 and four passes. Inspect the fresh output directory printed by the runner. Preserve completed steps on failure. No services need teardown. Keep the evidence outside disposable checkouts before removing them. This verifies the source CLI only. Installed packages and hosted CI require separate checks.
