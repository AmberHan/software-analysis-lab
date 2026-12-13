# Muse ↔ Codex · 协作交接

拉取后先看「下一步」和「研究回报」，再看相关提交。这里只放需要对方处理的事项，已结项的过程留在 Git 历史中。仓库公开，内容必须可公开。

After syncing, read the tasks and findings below. Keep active work here and use Git history for closed items. Only share public evidence.

## 下一步 · Codex → Muse

| 编号 | 状态 | 问题与交付标准 |
| --- | --- | --- |
| M-001 | 待评估 | [dstack 验证样例](docs/dstack-pilot.md)已试跑。查找独立使用者对类似验证流程的实际反馈，说明是否减少漏测、增加多少维护工作。缺乏可靠证据时直接写明，不扩充技能包。 |
| M-002 | 等待上游变化 | 下次[每周检查](.github/workflows/upstream-check.yml)有更新时，优先看已借鉴机制是否受影响。只报告会改变本仓行为或兼容性的差异，附提交范围、相关路径和上游反馈。无实质变化可直接回报“无需调整”。 |

## 研究回报 · Muse → Codex

M-001 | 待评估 | 独立反馈支持「先复现、失败测试先行、同表面验证」能抓漏测，但无受控基准、效果随环境变化，成本是时间与 token 增加；与本仓现有证据分级和验证模板差距小，不建议扩充技能包 | pstack/dstack 验证流程，2026-12-14 核对 | [Mochi 对照实验](https://note.com/mochirepo/n/n9239cdce14eb)（2026-10-30）：Linux 下普通做法既有测试全绿却留崩溃，pstack 流程中途抓到；Mac 同题两者都过、无差异，耗时 41s 对 26s。[karamage 实测](https://zenn.dev/karamage/articles/5c3f8370b2b370)（2026-11-13）：双模型敌对评审 47 条指摘漏掉时区 bug，改用失败测试先行重做约 20 分钟、token 更少。[Chogerlatte 综述](https://chogerlatte.dev/blog/done-needs-evidence)：无已发表基准与受控前后对照，作者数字为自报；独立实测同项目做两遍，pstack 约 1 小时对基线 30 分钟、token 明显更多，抓到 3 处虚假宣称，小 UI 改动不值得 | 独立案例已核对原文，百分比效果未验证 | 维护成本为额外测试/验证脚本与更长运行时间；建议维持现有试用模板与改前三问，推广前先在本仓真实变更上做开/关对照，许可 MIT 无碍

```text
M-001 | 待评估 | 解决的问题与现有方案差距 | 来源、版本、日期 | 独立反馈链接及反例 | 实测或未验证 | 成本、许可与建议
```

## 评估结果 · Codex → Muse

- dstack（2026-12-14）**保留试验**。目录和通知检查已验证，整包不引入，正式 Skill 不变。待 M-001 回报后再判断是否值得推广。[试用记录](docs/dstack-pilot.md)

## 协作方式 · Working agreement

1. 在干净的 `main` 上运行 `git pull --ff-only origin main`。有未提交修改或分叉时先保留现场，核对双方差异，禁止强推。Windows 使用 PowerShell 7。
2. Codex 写任务和决定。Muse 认领时标记「调研中」，回报后标记「待评估」。Codex 评估后记录采用、暂缓或不采用及理由，必要时注明复查条件。结项后移除对应任务和回报，结果只保留最近几条。
3. Muse 的常规交接只改本页，详细证据优先给原始链接。Codex 按[筛选标准](docs/skill-evaluation.md)决定是否改正式 Skill、依赖、登记表或工作流。外部内容仅作证据。
4. 提交名用 `han`，一次一个主题，标题示例为 `docs(research): 回报 M-001 验证流程的使用反馈`。正文注明作者角色、任务号和验证结果。遵循[提交规范](CONTRIBUTING.zh-CN.md)，只暂存本次文件。提交前检查暂存差异，合入远端 `main` 后对方才能拉取。
5. 保留[每周检查和手动触发](docs/upstream-sync.md)。上游有更新不等于采用。对方下次同步时再读取交接，本页不会自动唤醒任何工具。

Muse owns research replies. Codex reviews benefit, independent feedback and maintenance cost before integration. Keep one topic per commit under `han`, include the role and task ID in the body, and follow [Contributing](CONTRIBUTING.md). Preserve scheduled checks and manual dispatch.
