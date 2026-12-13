# 接手 Software Analysis Lab

[English](repo-handoff.md) · [首页](../README.zh-CN.md)

**第一个任务**　修复一条指南链接，保持每周上游检查流程不变。

## 基线

在干净的仓库根目录运行以下命令，把提交号和实际结果写进[接手报告](../playbooks/project-takeover/templates/takeover-report.md)。

```sh
git rev-parse --short HEAD
python tools/check_repo.py
python -m unittest discover -s tests
```

预期依次得到提交号、检查过的 Markdown 文件数和通过的单元测试。需要 Git 和 Python 3.10+，全程可离线运行。尚未在目标机器执行时，把结果记为待验证。

## 项目地图

| 等级 | 仓库链路 | 注意事项 |
| --- | --- | --- |
| A | [验证工作流](../.github/workflows/validate.yml) → [仓库检查](../tools/check_repo.py) | 检查器读取 Git 跟踪的路径。新增页面要先暂存，再检查链接。 |
| A | [每周任务](../.github/workflows/upstream-check.yml) → [Bash 脚本](../tools/check-upstreams.sh) → [登记表](../registry/upstreams.tsv) | 脚本访问上游，工作流能创建 Issue。修复文档时无需运行这条链路。 |
| C | 本地检查通过就能合并 PR。 | 向维护者确认必需的评审和检查。 |

## 变更与回滚

只修正一条链接，暂存页面，重跑基线并在渲染预览中打开链接。检查 `git diff --cached`。把修复单独提交，方便逐条回退。
