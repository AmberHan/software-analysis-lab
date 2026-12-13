# 改前三问 · Change review

[试填案例 / Worked review](../docs/dstack-pilot.md) · [任务入口 / Tasks](../docs/tasks.md)

先写下本次改动必须保留的一个事实和能推翻它的反例。改前记录基线，改后用同一输入验证。

Name one fact the change relies on and a counterexample that would disprove it. Repeat the baseline with the same input after the change.

| 问题 / Question | 需要记录的证据 / Record | 本次结论、来源与等级 / Finding, source, grade |
| --- | --- | --- |
| 现在怎样运行？ / How does it work? | 从输入到输出，附复现命令、实际结果和运行环境。 / Trace input to output with environment, command and observed result. | |
| 当初为何这样做？ / Why this design? | 引用明确说明动机的提交、PR 或决策记录。查不到就列为未知。 / Cite a decision, PR or commit that states the reason. Leave gaps open. | |
| 改动影响哪里？ / What else can change? | 列出调用方、数据格式、兼容行为和回退触发条件。 / List callers, data formats, compatibility constraints and rollback triggers. | |

## 分级 · Evidence grades

- **A**　观察或文档可直接支持的事实。运行时结论限定到实际跑过的环境和输入。 / Directly observed or explicitly documented. Limit runtime claims to tested inputs and environments.
- **B**　多条独立线索支持的推断，写明仍可能存在的其他解释。 / Inference from independent clues. Name a plausible alternative.
- **C**　未证实。给出能验证或推翻结论的下一步。 / Unverified. Give a test that could confirm or disprove the claim.

模拟通过只能证明对应模拟场景。关键前提仍为 C 时，将其列为未验证并写明影响，不能据此宣称通过。

A passing simulation confirms the simulated case. Flag an unverified critical assumption and its impact explicitly.

- [ ] 对照输入、修复前结果、修复后结果 / Same input, before and after
- [ ] 未覆盖的环境及验证方法 / Missing environments and next checks
- [ ] 需要回滚时恢复哪些文件和数据 / Files and data to restore on rollback
