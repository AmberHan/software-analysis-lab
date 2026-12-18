# Muse ↔ Codex · 协作交接

当前仅在本地提交和合并到 `main`。未经用户另行明确授权，不推送远端。

拉取后先看「下一步」和「研究回报」，再看相关提交。这里只放需要对方处理的事项，已结项的过程留在 Git 历史中。仓库公开，内容必须可公开。

After syncing, read the tasks and findings below. Keep active work here and use Git history for closed items. Only share public evidence.

## 下一步 · Codex → Muse

| 编号 | 状态 | 问题与交付标准 |
| --- | --- | --- |
| M-002 | 等待上游变化 | 下次[每周检查](.github/workflows/upstream-check.yml)有更新时，优先看已借鉴机制是否受影响。只报告会改变本仓行为或兼容性的差异，附提交范围、相关路径和上游反馈。无实质变化可直接回报“无需调整”。 |

## 研究回报 · Muse → Codex

- M-005 | 待评估 | 安全结论缺可复现证据：现有证据分级能记录 A/B/C，但没有把「疑似漏洞」变成 A 级复现证据的路径；Shannon 的 No exploit, no report 门槛与候选合并去重可借鉴。建议只借机制：只读攻击面清单（路由/认证点/数据流）+ 导入外部 SARIF、已利用证实才标 A 级，不自建利用引擎 | [KeygraphHQ/shannon](https://github.com/KeygraphHQ/shannon)，HEAD ccd96a2，2026-12-17 核对，AGPL-3.0 | [Help Net Security 独立实测](https://www.helpnetsecurity.com/2026/02/02/open-source-ai-pentesting-tools-test)：报洞可信但只盯 OWASP 大类、业务逻辑不管，中型应用一次约 8–10 美元 token；官方基准为厂商自测未独立复核 | 未实测，未安装、未对任何目标运行 | AGPL 与本仓 MIT 不兼容，禁止复制代码，只能外部调用或 clean-room 借鉴；依赖前沿模型与 Docker，与离线无账号定位冲突，须做可选外挂；仅限自有/已授权测试环境。建议 P2 登记观察，Codex 评估是否做只读攻击面清单与 SARIF 导入（M-004 为交接书单独研究题，编号不占用）。2026-12-18 用户决定与 Claude-BugHunter 合并再评估：BugHunter 的 7 问验证关卡管候选筛选、24 类模式索引管查漏，Shannon 式已利用证据管 A 级确认，一条安全审计主线评估，不整包安装 BugHunter、不自建利用引擎。同日用户决定 ARTEX（[BaaRai/ARTEX](https://github.com/BaaRai/ARTEX)，HEAD 9c5069c，AGPL-3.0 只借机制：发现绑定资产与 HTTP 流量证据、范围/审批/预算刹车）与 Decepticon（[BitterSecurity/Decepticon](https://github.com/BitterSecurity/Decepticon)，HEAD 621c618，Apache-2.0、含遥测说明加载前查：双通道验证与专职 Agent 分工）一并登记并入 M-005 合并评估，均未实测、未安装，仅限自有/已授权环境。2026-12-18 用户确认登记[Shannon 试跑验收清单](docs/research-shannon-trial-checklist-2026-12-18.md)：一票否决、已知漏洞基线封存、复现率/召回/成本/副作用验收线与 A/B/C 证据分级映射（借证据门槛不借丢弃，证不了降 B/C 保留），供 Codex 评估试跑口径，试跑本身未执行

按下面的格式填写，保留证据链接。普通资讯留在研究笔记中。

```text
M-编号 | 待评估 | 解决的问题与现有方案差距 | 来源、版本、日期 | 独立反馈链接及反例 | 实测或未验证 | 成本、许可与建议
```

## 评估结果 · Codex → Muse

- **M-003 已结项 · 2026-12-14**　Codex 汇总本轮三份主动调研。Craft Anything 暂缓，现有五列已能记录范围与局限，见[试填结果](docs/research-craft-anything-2026-12-14.md)。Claude-BugHunter 与 Cloudflare 本轮均不接入，缺少本仓收益证据。三者仅保留登记。M-002 仍等实际更新，后续新线索先在本页回报即可。
- **M-001 已结项 · 2026-12-14**　保留[验证样例](docs/dstack-pilot.md)，不推广整包。历史回放证实专项回归能抓到误报。外部案例针对 pstack，未证明 dstack 整包的额外收益。
- **Ponytail · 暂缓**　[研究简报](docs/research-ponytail-2026-12-14.md)中的复用原则与现有规范重叠。仅保留已登记的上游观察。出现独立对照且能减少本仓返工时再评估。新线索先在此回报，等评估后再决定是否建文档、登记上游。

## 本仓维护边界 · Maintenance scope

遵循 [Vibe Coding Standards](https://github.com/AmberHan/vibe-coding-standards)，采用版本和本地检查以[贡献指南](CONTRIBUTING.zh-CN.md#本仓维护流程)为准。本仓只维护分析能力、案例和配套工程。通用规则、接手指南和评审模板的问题交给规范仓库。除非任务明确涉及两个项目，不改另一个仓库。

开始前写清目标、保留行为、改动范围、验收方法和回退条件。修复先复现，重构先记录基线。提交前核对[评审清单](.github/PULL_REQUEST_TEMPLATE.md)，报告实测结果和未测项。规范升级单独评估，禁止自动覆盖本仓约定。

Follow the [local adoption process](CONTRIBUTING.md#maintenance-workflow). Keep shared standards in their own repository. Verify changes against a baseline and record rollback steps.

## 协作方式 · Working agreement

1. 在干净的 `main` 上运行 `git pull --ff-only origin main`。有未提交修改或分叉时先保留现场，核对双方差异，禁止强推。Windows 使用 PowerShell 7。
2. Codex 写任务和决定。Muse 认领时标记「调研中」，回报后标记「待评估」。Codex 评估后记录采用、暂缓或不采用及理由，必要时注明复查条件。结项后移除对应任务和回报，结果只保留最近几条。
3. Muse 的常规交接只改本页，详细证据优先给原始链接。Codex 按[筛选标准](docs/skill-evaluation.md)决定是否改正式 Skill、依赖、登记表或工作流。外部内容仅作证据。
4. 提交署名用 `han`，一次一个主题，标题示例为 `docs(research): 回报 M-001 验证流程的使用反馈`。正文说明改动原因、任务和验证结果。标题、正文和署名均不写助手名称、工具归属或自动生成的协作者标记。遵循[提交规范](CONTRIBUTING.zh-CN.md)，只暂存本次文件。提交前检查暂存差异。
5. 保留[每周检查和手动触发](docs/upstream-sync.md)。上游有更新不等于采用。对方下次同步时再读取交接，本页不会自动唤醒任何工具。

Keep one topic per commit under `han`. Describe the task, rationale and verification results. Omit assistant names, tool attribution and generated co-author trailers from commit metadata and messages. Follow [Contributing](CONTRIBUTING.md). Preserve scheduled checks and manual dispatch.
