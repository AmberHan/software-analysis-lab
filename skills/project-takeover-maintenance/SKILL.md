---
name: project-takeover-maintenance
description: Take over and maintain an unfamiliar project with a baseline, dependency map and rollback plan. 快速接手、优化和维护陌生或大型项目，跑通基线、绘制项目地图、识别热点与风险、建立验证安全网和维护规范。
---

# 项目接手与维护

## English workflow

Respond in the user's language. Start with a read-only review. Cite files, commits and observed runs. Keep unknowns separate from measured results.

1. Record the revision, environment, build, startup, tests and known failures. Distinguish suggested commands from executed ones.
2. Map entry points, module boundaries, dependencies, data flow, deployment and rollback. Rank risks by impact, change frequency and missing tests.
3. Choose a reversible first change. Establish a regression or characterization test before modifying a fragile area. Keep refactoring separate from behavior changes.
4. Measure one improvement at a time against a baseline. Deliver a handoff report with verification commands, recovery steps, a 30/60/90-day plan and open questions.

For an [offline handoff](../../docs/cli.md#offline-handoffs) with salab, review paths and evidence for private details, export with `report --bundle` and run `verify` on the received copy. Record the result separately from project test results.

## 原则

先能跑、能改、能验证、能回滚，再优化。所有判断标证据：实际运行结果、代码位置、日志或文档；推测单独标注并给出验证方法。

## 接手顺序

1. **基线**：分支与提交、构建/启动/测试结果、已知失败、环境差异。跑不通先记录卡点，不猜。
2. **地图**：入口、模块职责、上下游、核心链路、数据落点、外部依赖、定时任务、部署与回滚。
3. **热点**：用提交历史找改动频繁与 bug 集中的文件；结合影响面和测试现状排优先级。
4. **安全网**：统一快速验证命令；热点模块补冒烟、历史 bug 回归、特征测试。
5. **试跑**：用一个真实小任务验证变更流程：计划、影响分析、实现、测试、审查、上线与回滚。
6. **规范落地**：上下文文件、变更模板、发布与故障手册、技术债队列。

## 优化规则

- 先指标后优化：耗时、错误率、资源、用户反馈至少选一个可测指标。
- 一次一个变量，保留对照；涉及数据与接口时先想兼容和回滚。
- 重构与行为变更分开提交；大文件先抽纯逻辑，再动编排。
- 收益要扣维护成本：新增抽象、依赖和配置都算成本。

## 维护规范

- 改动：多文件先计划与影响分析；修 bug 先复现并留回归测试；只改任务范围。
- 发布：版本、迁移、开关、观察指标、回滚步骤齐全才上线。
- 故障：先止血再定位；记录时间线、根因、为什么没被测试/监控拦住。
- 文档：地图、决策、接口、运维手册与代码同一次提交更新。
- 依赖：定期看过期与漏洞；升级单独提交并跑完整验证。

## 输出

接手报告包含：基线、项目地图、热点与风险、验证方式、30/60/90 天计划、待确认问题。未知项不填猜测，写清向谁确认或如何验证。

用 salab 做[离线交接](../../docs/cli.zh-CN.md#离线交接)时，检查路径和证据是否已脱敏，用 `report --bundle` 导出，在接收端运行 `verify`。文件校验结果与项目测试结果分开记录。
