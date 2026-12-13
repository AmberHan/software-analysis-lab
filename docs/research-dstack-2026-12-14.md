# dstack 研究简报与提取方案（2026-12-14，交 Codex 评估）

> 后续进展见[试用记录](dstack-pilot.md)。下文保留研究时的候选建议和待决问题。

> 角色分工：Muse 做技术研究与候选方案；是否采用、如何集成由 Codex 结合
> 现有架构判断，Han 最终确认。本文不改动现有 Skill 正式版、架构、代码、
> 依赖与自动化配置。

## 来源与证据

- 对象：[EvilIrving/prompts-can 的 dstack 目录](https://github.com/EvilIrving/prompts-can/tree/promptpaste/dstack)，
  分支 `promptpaste`，核对提交 `ebe4b06`（2026-12-14，`git ls-remote` 核实，
  HEAD 与该分支一致）。
- 性质：Lauren Tan 的 pstack 的 harness-agnostic fork。61 个技能、
  22 个 playbook、25 条原则，全部为纯 `SKILL.md`；MIT，版权署名 Lauren Tan。
- 核查方式：只读文本（README、onacat-mode、bug-fix playbook、how、why、
  blast-radius、create-verification-skill），未运行其任何脚本。
- 与本仓关系：`prompts/07-agent-text-audit.md` 已改编自同一作者的审计
  提示词，本包是同源上游的完整形态。
- 注意同名异物：另有一个 GPU 编排项目也叫 dstack，与本对象无关，
  登记与引用时写全来源防混淆。

## 结论

优先级 **P1：只提取机制，不整包安装。** 61 个技能与已装的 Matt Pocock
核心技能、候选中的 Addy Osmani Agent Skills 大面积重叠，整包引入会触发
冲突并膨胀上下文预算。其独有价值在三处机制，正好补本仓与大型项目维护的
缺口。

## 提取清单（按优先级）

### P0-1 how / why / blast-radius 三件套与证据阶梯

- 机制：`how` 讲运行时行为，`why` 从提交与 PR 记录查设计动机，
  `blast-radius` 查改动在别处的影响；安全结论按证据阶梯分级，
  最高级是跑真实代码证明「安全所依赖的那一个事实」，证明不了明写
  unproven，不写听起来对的分析。
- 落点建议：并入项目接手流程与 `templates/merge-gate.md` 的候选版，
  作为改前检查三问；证据阶梯与现有证据分级（A/B/C）对齐映射，
  不另起一套口径。
- 验收：拿本仓一个真实小改动试填，检查三问产出是否可复核、
  证据等级标注是否与实际证明程度一致。

### P0-2 验证技能生成模板

- 机制：`create-verification-skill` 为项目生成常驻 verify 技能
  （启动、doctor 健康检查、按用户路径驱动、证据、清理），配 top 3-5
  功能地图，且生成的技能必须先自跑一遍才算交付。
- 落点建议：新增 `templates/verify-skill.md` 候选模板，与现有
  `templates/verify.sh`（单次门禁）分工：模板管常驻验证资产，
  脚本管单次执行。先在本仓试生成一份，再考虑带进大型内网项目一个模块。
- 验收：生成的 verify 技能能在干净环境按其自身说明跑通一个功能并留证；
  清理不删证据。

### P1 任务路由表

- 机制：入口按任务类型匹配 playbook，步骤进 todo，技能按需拉取；
  原则是一条规则一个技能，决策时点名引用。
- 落点建议：本仓加一张路由表（任务类型 → playbook/提示词 → 原则 →
  证据要求），作为 prompts 00-08 与接手 playbook 的入口索引；
  不引入其 onacat 人设与自治规则（「just do it / never block on the
  human」与本仓确认边界冲突，提取时重写）。
- 验收：给 5 类典型任务（竞品分析、接手、修 bug、重构、安全审计）
  各走一遍路由，落点唯一、无死链。

### P2 原则库精选

- 从 25 条中挑约 8 条改编登记：laziness-protocol、subtract-before-you-add、
  prove-it-works、sequence-verifiable-units、encode-lessons-in-structure、
  fix-root-causes、test-behavior-not-implementation、guard-the-context-window。
- 每条注明与本仓现有规范的重叠处，重叠的只补差异，不重复登记。

### P3 观察项

- session-pickup / pause-safely 两个 playbook 对长任务交接有参考价值，
  等多 Agent 协作规范下次修订时再评估。
- 可移植设计（frontmatter 只留 name/description/license、harness 差异
  收于一文件、模型按角色配置不硬编码）作为本仓 Skill 格式的对照样本。

## 明确不做

- 不整包安装 61 个技能；不引入其脚本（bootstrap、watch-pr、
  worktree-audit 等）未经安全审查不运行、不复制。
- 不照搬自治与人设规则；不复制原文进本仓，提取均为中文改编并注明来源
  与 MIT 归属。
- ketchup-video、bro、形式化验证、TypeScript 专项等与当前项目无关或
  待定的部分不提取。

## 成本与风险

- 成本：P0 两项各一份候选文档加一次试跑；P1 一张表；无新依赖。
- 风险：与 Addy Osmani 候选包评估重叠，建议两包只保留一套提取路线
  （dstack 的三件套与验证生成器更贴大型项目维护，Addy 的独有技能
  单独评估）；fork 分支可能与上游 pstack 漂移，已登记
  `registry/upstreams.tsv` 每周检查，重大变化人工判断是否吸收。

## 待 Codex / Han 决定

1. P0-1 证据阶梯与现有 A/B/C 分级如何映射（合并还是并列标注）。
2. verify 技能模板先在本仓试还是直接按内网项目形态设计。
3. Addy Osmani 候选包是否降级为只评估独有技能，避免双线提取。
