# 已采用

| 名称 | 中文简介 | 来源 | 采用日期 | 验证方式 | 更新指令 |
|---|---|---|---|---|---|
| competitor-software-analysis | 自有 Skill：竞品功能盘点、静态/动态分析、借鉴决策与证据分级 | 本仓库 `skills/` | 2026-12-13 | 待首个真实案例验证 | 随本仓库迭代，案例复盘后更新 |

第三方 Skill 通过评估后登记到这里，并同步到 agent-skill-registry 清单与 bundles。

## 自研命令行功能

2026-12-15 · [自动分析](../docs/automatic-analysis.md)。采用定义与引用分离、反向调用遍历、竞品逐格溯源。Python 采用标准库，JS/TS 可选用 TypeScript 5.9.3 编译器。未引入其他项目的代码或技能包。[来源、边界、验证与回退](../docs/analysis-sources.md)。

2026-12-15 · [离线交接包](../docs/cli.zh-CN.md#离线交接)（格式 1）。参考离线迁移样例的版本清单和交付后自检思路，独立实现文件摘要比对与证据复核。未引入外部插件、配置或依赖。维护范围为 [salab/bundle.py](../salab/bundle.py) 和命令入口，用 [CLI 回归测试](../tests/test_cli.py) 验证同大小改动、文件缺失和错误摘要。回退时继续使用 `report -o`，五列证据格式不变。
