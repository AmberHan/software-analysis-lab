# 任务显示成功，通知去哪儿了？

[English](README.md) · [证据表](evidence.zh-CN.tsv) · [生成的报告](report.zh-CN.md) · [命令行指南](../../docs/cli.zh-CN.md)

**决策**　部分仓库查询失败时，已确认的更新仍应通知维护者，同时让本次检查保留失败状态。

## 复现与定位

在 `26468f4` 中，每周任务为了读取检查脚本的退出码，关闭了出错即停。关闭状态一直延续到 Issue 查询和创建。查询失败被当成已有同名 Issue，创建失败后流程仍主动返回成功。遇到部分查询失败，更新通知又会整个跳过。

现在，[通知脚本](../../tools/notify-upstreams.sh)单独保存检查结果，按实际更新行处理通知，并保留通知错误。[工作流](../../.github/workflows/upstream-check.yml)和测试调用同一个脚本。

## 离线验证

在仓库根目录使用 Bash 或 Git Bash 运行[七种场景](../../tests/test_upstreams.sh)。测试用本地函数模拟 Git 和 GitHub，不创建真实 Issue。

```sh
bash tests/test_upstreams.sh
python -m salab report . --lang zh --evidence examples/upstream/evidence.zh-CN.tsv
```

| 场景 | 修复前退出码 | 修复后退出码 | 修复后新增模拟 Issue |
| --- | --- | --- | --- |
| 无更新 | — | 0 | 0 |
| 有更新 | — | 0 | 1 |
| 已有提醒 | — | 0 | 0 |
| 所有查询失败 | — | 2 | 0 |
| 有更新且部分查询失败 | 2，漏通知 | 2 | 1 |
| 查询 Issue 失败 | 0 | 3 | 0 |
| 创建 Issue 失败 | 0 | 4 | 0 |

横线表示未测量旧行为。3 和 4 是测试设定的错误码。七种场景全部符合预期，测试脚本才会成功退出。

## 解读报告

[已保存的报告](report.zh-CN.md)来自 `1d2ddb9` 的干净快照，当前仓库文件数会不同。在包含该提交的克隆中，使用下面的命令可复现当时的目录统计。请使用尚不存在的输出文件名和空目录。

```sh
git archive -o snapshot.zip 1d2ddb9
python -m zipfile -e snapshot.zip snapshot
python -m salab report snapshot --lang zh --evidence examples/upstream/evidence.zh-CN.tsv
```

命令行工具负责盘点路径和排版证据，通知行为由 Bash 测试验证。线上权限仍需等一次正常定时任务产生更新后再核对。如果出现重复提醒，先暂停定时任务，检查同名 Issue 查询逻辑后再恢复。
