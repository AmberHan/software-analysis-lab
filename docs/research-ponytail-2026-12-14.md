# Ponytail 研究简报与提取方案（2026-12-14，交 Codex 评估）

> **评估结果 · 暂缓 / Deferred**　已有[扩展选型](https://github.com/AmberHan/software-analysis-lab/blob/c1cf754fbd79ed750b2491454797e7455ae01344/docs/extension-selection.md)和[验证试验](dstack-pilot.md)覆盖查重和行为验证。[上游基准](https://github.com/DietrichGebert/ponytail/tree/5cc61361772831d090f2f4c37129580d3be692ff/benchmarks)属于维护者自测。下文保留原始提案，暂不新增规则、插件或台账。若有独立对照且本仓任务能减少返工、保持测试覆盖，再复核。

> 角色分工：Muse 做技术研究与候选方案；是否采用、如何集成由 Codex 结合
> 现有架构判断，Han 最终确认。本文不改动现有 Skill 正式版、架构、代码、
> 依赖与自动化配置。

Ponytail（DietrichGebert/ponytail）
https://github.com/DietrichGebert/ponytail
2026-12-02 首查，2026-12-14 01:45 复核官方仓库
编码 Agent 默认多写代码：重复造轮子、装不必要的库、手写已有
组件，放大维护面、出错面与评审成本。主张「最好的代码是没写的代码」。
一段核心提示词（`skills/ponytail/SKILL.md`）+ 20 种 Agent 的
适配打包；命令含 review（读改动触及的代码不只看 diff）、audit（全仓
排序）、debt（shortcut 注释台账）、task-to-pr（worktree + 评审循环，
不自动合并）；强度分 lite/full/ultra/off。
复用阶梯：先理解问题、读相关代码、追真实流程，再逐级
停在第一个成立的台阶——1 需要存在吗 2 代码库已有吗 3 标准库 4 平台原生
5 已装依赖 6 一行解决 7 最小实现 + 一个小测试。护栏：信任边界校验、
数据丢失处理、安全、无障碍不许砍；回复须说明跳过了什么、没查什么、
风险是什么。
本仓规范重证据与验证，但缺「动笔前先查复用」的
决策顺序；merge-gate 查的是写完之后，没有写之前的最小化检查。
官方宣称（维护者自测）：Ponytail 5 在 Claude Code 同
Agent 对照，39 任务含真实 FastAPI+React 仓库、Opus 5.5、每任务 5 跑，
代码 -53%、tokens -45%、成本 -26%、时间 -41%，98% 风险逻辑带测试
（无技能 68%），6 个安全任务 30 跑全过。历史口径：最初「少写 80–94%」
被批基线注水，作者认账重做真实 Agent 基准修正为约 -54%；独立评测方称
新数字未复现。引用须区分自报与复现，不得当已证实结论。
MIT。官方提醒只从 GitHub 官方仓或 npm
`@dietrichgebert/ponytail` 安装，不含.exe/.dll，含者为仿冒。
整包含 hooks/scripts，装前须安全审查；核心机制
只是一段提示词，提取成本低。常开会占上下文，强度需按任务调。
「少写」过度砍掉必要抽象与可读性；ultra 档激进；与已装
Matt Pocock 的 implement/tdd、候选 Addy Osmani 包职责重叠；基准数字
为自报，效果随任务类型变化。
`templates/global-agent-rules.md` 候选版加
复用阶梯；`templates/merge-gate.md` 候选版加「写之前」检查项；
项目接手 playbook 的改前检查。均先出候选版，不直接改正式版。

- P1：把复用阶梯改编为中文条目并入全局规则模板候选版，保留护栏与
「说明跳过项」要求，与现有证据分级对齐。
- P1：merge-gate 候选版加三问：能不写吗、能复用吗、砍了什么没砍什么。
- P2：shortcut/debt 台账机制评估：延期项注释格式 + 定期收割清单，
与现有技债队列合并而非另起一套。
- P3：review/audit 命令只观察，不引入；本仓已有报告复核与安全审计
提示词，避免重复。
同一真实小任务开/关阶梯各跑两次（对照实验），比 diff 行数、
复用命中、安全项与测试是否齐全；预先定保留规则，留出任务复验。
P1：机制提取价值高、成本低；整包安装 P3，
先安全审查 hooks/scripts 再议。

## 明确不做

- 不整包安装、不常开 ultra；不把 -53% 等自报数字写进本仓对外材料
作为已证实结论；不复制其提示词原文，只改编机制并注明来源。
