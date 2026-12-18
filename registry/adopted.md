# 已采用

| 名称 | 中文简介 | 来源 | 采用日期 | 验证方式 | 更新指令 |
|---|---|---|---|---|---|
| competitor-software-analysis | 自有 Skill：竞品功能盘点、静态/动态分析、借鉴决策与证据分级 | 本仓库 `skills/` | 2026-12-13 | 待首个真实案例验证 | 随本仓库迭代，案例复盘后更新 |
| package-evidence | 自有可选 Skill：安装包证据复核与版本可比性 | [本仓指南](../skills/package-evidence/SKILL.md) | 2026-12-18 | 对照拆分包和通用包、声明与实际可用性，真实案例待验证 | 按需获取，不加入默认订阅 |

用户可以通过[本地更新](../docs/cli.zh-CN.md#本地更新)同步自有 Skill。可选订阅由[来源清单](../salab/skill_sources.py)单独管理。订阅规范仓库的接手 Skill 不改变本仓采用的规范版本。`update --include rea-version` 只跟踪版本，`skill fetch rea` 独立下载指南。新增默认 Skill 需先评估并登记。

2026-12-18 · [按需逆向指南](../docs/cli.zh-CN.md#按需技能库)包括五个上游入口 `reverse-engineering`、`rea`、`chrome-devtools-mcp`、`archify`、`cli-anything` 和三份本仓指南 [Zword](../skills/zword/SKILL.md)、[GhidraMCP](../skills/ghidra-mcp/SKILL.md)、[Frida MCP](../skills/frida-mcp/SKILL.md)。[版本和校验值](../salab/skill_cache.py)按项固定，[测试](../tests/test_skills.py)覆盖选择、确认、校验与移除。`skill remove 名称` 移除该项缓存。

## 自研命令行功能

2026-12-15 · [自动分析](../docs/automatic-analysis.md)。采用定义与引用分离、反向调用遍历、竞品逐格溯源。Python 采用标准库，JS/TS 可选用 TypeScript 5.9.3 编译器。未引入其他项目的代码或技能包。[来源、边界、验证与回退](../docs/analysis-sources.md)。

2026-12-15 · [离线交接包](../docs/cli.zh-CN.md#离线交接)（格式 1）。参考离线迁移样例的版本清单和交付后自检思路，独立实现文件摘要比对与证据复核。未引入外部插件、配置或依赖。维护范围为 [salab/bundle.py](../salab/bundle.py) 和命令入口，用 [CLI 回归测试](../tests/test_cli.py) 验证同大小改动、文件缺失和错误摘要。回退时继续使用 `report -o`，五列证据格式不变。
