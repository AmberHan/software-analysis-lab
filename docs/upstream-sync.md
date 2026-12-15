# 上游开源项目同步策略

通知由 [notify-upstreams.sh](../tools/notify-upstreams.sh) 处理。有已知更新且部分查询失败时，先处理通知，再保留失败状态。查询或创建 Issue 失败同样会导致任务失败。用 `bash tests/test_upstreams.sh` 可运行[离线回归场景](../examples/upstream/README.zh-CN.md)。

每次运行都把当前结果写入 [GitHub Actions 运行摘要](https://github.com/AmberHan/software-analysis-lab/actions/workflows/upstream-check.yml)。同名 Issue 尚未关闭时不会重复创建，复核时以最新一次摘要为准。Muse 通过[交接页](../AGENTS.md)报告与本仓有关的变化，Codex 决定是否需要更新并验证。检查本身不会改写仓库、安装 Skill 或触发自动合并。

通用团队规范由 [Vibe Coding Standards](https://github.com/AmberHan/vibe-coding-standards) 单独维护。[本仓维护流程](../CONTRIBUTING.zh-CN.md#本仓维护流程)记录采用版本。每周检查只提供上游变化线索，规范版本的调整另行评审。

本仓库参考了多个开源项目，但**不复制它们的源码**，只登记来源、借鉴思路、沉淀自己的提示词与规范。所以同步分三种情况，处理方式不同：

## 1. 只借鉴思路（本仓库现状）

以[验证试验](dstack-pilot.md)为例，本仓保留的是适用于 `salab` 的复现命令和示例。上游更新不会自动改写这些内容。只需在登记时注明来源与日期，上游有重大变化时人工判断是否吸收。

## 2. 登记的候选/已采用工具

如 Zword、Rust Anything 和各类逆向 Skill/MCP：登记在 `registry/candidates.md`，上游提交号记录在 `registry/upstreams.tsv`。定期跑只读检查：

```sh
tools/check-upstreams.sh
```

脚本用 `git ls-remote` 只读查询[登记表](../registry/upstreams.tsv)第六列 `ref`。默认用 `HEAD`，也支持完整分支名，例如 `refs/heads/promptpaste`。旧五列记录继续使用 `HEAD`。指定分支缺失时报告失败，不退回默认分支。

检查粒度是整个分支。dstack 有更新提醒时，先确认改动是否涉及 `dstack/` 目录，再决定是否需要重新评估。人工复核后更新登记的提交号和日期，并在提交说明中记录决定。仅核对来源不会自动安装或更新工具。

建议节奏：每周一次。仓库已配置 GitHub Actions（`.github/workflows/upstream-check.yml`）每周日 20:30（北京时间）自动运行检查脚本，有更新时自动开 Issue 提醒人工确认，无变化不打扰；也可手动触发。注意 GitHub 规定公开仓库 60 天无活动会停用定时工作流，仓库保持更新即可。

## 3. 真正引入代码时

如果将来把某个上游 Skill 或工具的代码纳入使用：

- 优先用包管理器或官方安装方式，拉最新版，登记锁定版本；
- 必须 vendoring（把代码放进仓库）时用 git submodule 指向官方仓库并锁定提交，升级时显式 bump 提交号，保留许可证与出处；
- 升级前先看变更、安全审查脚本，再在无害样本上试跑，通过后才更新。

## 别人拉本仓库

别人 `git clone` / `git pull` 拿到的是本仓库 main 的最新内容，我们每次提交推送后他们即可更新。仓库里登记的上游链接始终指向官方仓库，他们要装工具时按链接拉上游最新版；`upstreams.tsv` 里的提交号只是我们上次核对的记录，不锁版。
