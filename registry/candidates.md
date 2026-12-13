# 候选 Skill / MCP（待评估）

> 2026-12-13 首批线索，来自公开搜索，尚未试用、未采用。评估按 `docs/skill-evaluation.md` 执行，先安全审查、再小样本试跑。

| 名称 | 中文简介 | 来源 | 类型 | 状态 |
|---|---|---|---|---|
| Zword | 面向 AI Agent 的反编译引擎，CLI + MCP，输出带字节证据与 complete/partial 状态的伪 C，适合快速分诊 | https://github.com/sai2fast/zword | 工具/MCP | 已实测（2026-12-13）：inspect /bin/ls 0.018s、decompile main 0.29s；Apache-2.0。注意项目很新、基准为作者自测，关键结论用 Ghidra/IDA 交叉验证。不把源码与二进制复制进本仓库，只登记来源与用法 |
| Rust Anything | 把应用逐个函数移植到 Rust 并用录制回放验收：record 原行为、diff/gate 比对、enable/disable 可切回，analyze 不花模型 token 出优先级 | https://github.com/erkamyaman/rust-anything | 工具/Skill/MCP | 待评估（2026-12-13 登记）：MIT、本地运行无遥测；官方战绩需注意 fallback 与跳过项口径，见仓库 README。价值不只在 Rust，其 record/gate 模式可推广为老项目重构的特征测试门禁 |
| claude-reverse-engineering-skill | 给 Claude Code/Codex 的逆向工作流 Skill：识别文件、选已装工具、无头反编译、梳理网络面、带地址出报告 | https://github.com/EncidXVII/claude-reverse-engineering-skill | Skill | 待评估 |
| REA (Reverse Engineer Anything) | 一个 MCP 覆盖二进制、应用与运行时行为逆向，强调从喜欢的功能追到二进制层 | https://github.com/morluto/rea | MCP | 待评估 |
| GhidraMCP | 把 Ghidra 静态分析能力暴露给 Agent 的 MCP 服务 | https://github.com/13bm/GhidraMCP | MCP | 待评估 |
| frida-mcp | Frida 动态分析 MCP：会话、脚本注入、进程与内存观察，跨平台 | https://github.com/fuzzmind/frida-mcp | MCP | 待评估 |
| Addy Osmani Agent Skills | 26 个生产级工程技能覆盖定义/规划/构建/验证/评审/上线，带验证门与反合理化表，可装进 70+ Agent 工具 | https://github.com/addyosmani/agent-skills | Skill 包 | 待评估（2026-12-13 登记）：MIT。注意与已装的 Matt Pocock 8 个核心技能大面积重叠（spec/plan/tdd/review），不要整包安装；优先评估其独有技能：constraint-driven-development、doubt-driven-development、source-driven-development、deprecation-and-migration、security-and-hardening。先安全审查脚本与 hooks，再小样本试跑 |

评估时重点核对：许可证、最近维护、脚本是否安全、是否要求外传样本、与内网环境的兼容性（离线可用性）。
