# dstack 试用记录 · Pilot review

[原始简报 / Research brief](research-dstack-2026-12-14.md) · [改前三问 / Review form](https://github.com/AmberHan/software-analysis-lab/blob/c1cf754fbd79ed750b2491454797e7455ae01344/templates/change-review.md) · [任务入口 / Task guide](tasks.md)

**范围 / Scope**　参考 Muse 登记的 [dstack 快照](https://github.com/EvilIrving/prompts-can/tree/ebe4b062c25a86cbc4a93f478ba66033c8b0fbc7/dstack)（简报标注 Lauren Tan、MIT）。本仓独立编写模板和验证脚本，沿用 A/B/C。正式 Skill 保持原样，Addy 候选继续只评估独有能力。

This trial uses the ideas described in the brief. No third-party skills, scripts or autonomy settings were installed. The two existing skills are unchanged. Evaluate overlapping candidates only for distinctive capabilities.

## 真实变更 · Following the intended branch

**关键前提**　上游默认分支变化、目标分支保持不变时，检查器不应创建更新提醒。

**Invariant** — Moving the default branch alone should never create an update alert for a separately tracked branch.

| 问题 / Question | 结论与证据 / Findings and evidence |
| --- | --- |
| 如何运行 / How | **A** · 在 `abd9013` 的旧检查器上模拟默认分支变化，`unchanged` 出现一次误通知。修复 `4280dc6` 后同一场景退出 0，通知数为 0。 / The same simulated input went from one false notification to zero. |
| 为什么 / Why | **A** · `5f6c1c7` 明确登记了 `promptpaste`，当时它和默认分支都指向 `ebe4b06`。**C** · 原检查器作者是否预期两者永远相同，需向原维护者确认。 / The target branch is documented. The original author's intent is unknown. |
| 影响面 / Impact | **A** · [登记表校验](../tools/check_repo.py)兼容五列，分支字段须为 HEAD 或完整分支名。[通知回归](../tests/test_upstreams.sh)验证错误引用退出 2 且不创建通知。 / Legacy rows still validate. A mismatched ref fails without an alert. |
| 仍需复核 / Follow-up | **B** · 目录外改动也可能触发提醒，依据是检查器比较分支提交号，通知脚本按更新行处理。应核对实际目录差异。 / A change elsewhere in the same branch can still trigger review. Inspect the directory diff. |

复核命令 / Reproduce from the repository root with Git Bash or Bash.

```sh
python tools/check_repo.py
python -m unittest discover -s tests
bash tests/test_upstreams.sh
```

八个离线场景均通过。若分支支持影响其他候选，回退时同步恢复登记表、校验器和查询脚本，再重跑测试。没有创建真实 Issue。

All eight simulated cases passed. If other entries regress, restore the registry, validator and query script together and rerun the checks. No live issues were created.

### M-001 · 2026-12-14

在两个干净的 Git 归档中回放通知测试。旧版 `abd9013` 的七项测试全部通过。只换入 `4280dc6` 的 `tests/test_upstreams.sh`，旧版就因多出一条模拟通知而失败。修复版运行同一套新测试，八项全部通过。保留针对具体故障的验证，暂不扩大 Skill 使用范围。

[Mochi](https://note.com/mochirepo/n/n9239cdce14eb) 和 [karamage](https://zenn.dev/karamage/articles/5c3f8370b2b370) 的案例针对 pstack。[综述](https://chogerlatte.dev/blog/done-needs-evidence/)也指出对照证据有限。本次只比较测试覆盖，未测量引入 dstack 整包后的耗时或收益。

The old suite passed all seven checks on the faulty revision. The updated suite caught one false notification on that same revision and passed all eight checks after the fix. Keep the targeted regression. This replay did not compare agents with and without dstack.

## 验证模板试跑 · Clean verification

按[示例 Skill](../examples/verify-salab/SKILL.md)在 `8f8fabc` 的干净 Git 归档中执行，Windows、Python 3.13.7、salab 0.1.0。初始化、接手、中文报告均返回 0。第二次写入相同路径被拒绝，退出 2，文件字节未变。每次运行保留独立证据目录。

In a clean archive, `python tools/verify_salab.py` passed all four checks. The runner retains the TSV, handoff, report and execution log. This establishes source CLI behavior on Windows. It does not measure either production skill's quality.

## 原则取舍 · What changed

| 研究项 / Research ideas | 本仓已有规范与本次差异 / Existing practice and delta |
| --- | --- |
| laziness-protocol · subtract-before-you-add | [扩展选型](https://github.com/AmberHan/software-analysis-lab/blob/c1cf754fbd79ed750b2491454797e7455ae01344/docs/extension-selection.md)已有先查重原则，保留现有技能，仅试用模板。 / Reuse the current skills. |
| prove-it-works · test-behavior-not-implementation | [维护规范](https://github.com/AmberHan/software-analysis-lab/blob/c1cf754fbd79ed750b2491454797e7455ae01344/docs/maintenance-standards.md)已有行为验收，新增同一输入下的通知数量和退出码对照。 / Compare observable exit codes and alerts. |
| sequence-verifiable-units · fix-root-causes | [团队流程](https://github.com/AmberHan/software-analysis-lab/blob/c1cf754fbd79ed750b2491454797e7455ae01344/docs/team-ai-workflow.md)已有小步交付，分支声明、校验和查询作为一次可回退变更。 / Keep the branch contract in one reversible change. |
| encode-lessons-in-structure · guard-the-context-window | [文本复核](https://github.com/AmberHan/software-analysis-lab/blob/c1cf754fbd79ed750b2491454797e7455ae01344/prompts/07-agent-text-audit.md)已有按需加载思路，新增一个任务索引和可重复运行的验证样例。 / Use one task index and a repeatable trial. |

长任务暂停与恢复机制保留观察，待真实交接案例后复评。 / Revisit pause and resume workflows after a longer handoff trial.
