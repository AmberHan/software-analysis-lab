# 候选 Skill / MCP（待评估）

> 候选项目按行记录试用状态，登记或试用不代表已采用。评估按 `docs/skill-evaluation.md` 执行，先安全审查、再小样本试跑。

| 名称 | 中文简介 | 来源 | 类型 | 状态 |
|---|---|---|---|---|
| Zword | 面向 AI Agent 的反编译引擎，CLI + MCP，输出带字节证据与 complete/partial 状态的伪 C，适合快速分诊 | https://github.com/sai2fast/zword | 工具/MCP | 已实测（2026-12-13）：inspect /bin/ls 0.018s、decompile main 0.29s；Apache-2.0。注意项目很新、基准为作者自测，关键结论用 Ghidra/IDA 交叉验证。不把源码与二进制复制进本仓库，只登记来源与用法 |
| Rust Anything | 把应用逐个函数移植到 Rust 并用录制回放验收：record 原行为、diff/gate 比对、enable/disable 可切回，analyze 不花模型 token 出优先级 | https://github.com/erkamyaman/rust-anything | 工具/Skill/MCP | 待评估（2026-12-13 登记）：MIT、本地运行无遥测；官方战绩需注意 fallback 与跳过项口径，见仓库 README。价值不只在 Rust，其 record/gate 模式可推广为老项目重构的特征测试门禁 |
| claude-reverse-engineering-skill | 给 Claude Code/Codex 的逆向工作流 Skill：识别文件、选已装工具、无头反编译、梳理网络面、带地址出报告 | https://github.com/EncidXVII/claude-reverse-engineering-skill | Skill | 待评估 |
| REA (Reverse Engineer Anything) | 一个 MCP 覆盖二进制、应用与运行时行为逆向，强调从喜欢的功能追到二进制层 | https://github.com/morluto/rea | MCP | 待评估 |
| GhidraMCP | 把 Ghidra 静态分析能力暴露给 Agent 的 MCP 服务 | https://github.com/13bm/GhidraMCP | MCP | 待评估 |
| frida-mcp | Frida 动态分析 MCP：会话、脚本注入、进程与内存观察，跨平台 | https://github.com/fuzzmind/frida-mcp | MCP | 待评估 |
| Addy Osmani Agent Skills | 26 个生产级工程技能覆盖定义/规划/构建/验证/评审/上线，带验证门与反合理化表，可装进 70+ Agent 工具 | https://github.com/addyosmani/agent-skills | Skill 包 | 待评估（2026-12-13 登记）：MIT。注意与已装的 Matt Pocock 8 个核心技能大面积重叠（spec/plan/tdd/review），不要整包安装；优先评估其独有技能：constraint-driven-development、doubt-driven-development、source-driven-development、deprecation-and-migration、security-and-hardening。先安全审查脚本与 hooks，再小样本试跑 |
| Cloudflare Security Audit Skill | 把安全审计流程写进代码而非全靠模型发挥，官方称 10 个真实历史漏洞盲测找到 7 个 | https://github.com/cloudflare/security-audit-skill | Skill | 待评估（2026-12-14 登记，P1）：MIT，86,854 星（2026-12-14 核对）。只提取三件套（脚本编排模型只审阅、小单元只读两遍检查、跨单元跟进与机器可读报告）不整包，方案见 `docs/research-cloudflare-security-audit-2026-12-14.md`，与 Claude-BugHunter 一起评估定主线；盲测 7/10 为官方宣称未复现 |
| Context Mode | 本地插件让工具输出不再塞满上下文，号称上下文用量减少 99% | https://github.com/mksglu/context-mode | 插件 | 待评估：宣称需实测，重点看是否丢关键信息、与现有工具是否冲突 |
| Archify / GitDiagram | 把想法、计划或代码库变成可交互架构图 | https://github.com/tt-a1i/archify 、 https://github.com/ahmedkhaleel2004/gitdiagram | Skill/工具 | 待评估：项目接手画地图、竞品结构可视化，二选一试 |
| Orca | 多 Agent 并排编排器，各占一个 git worktree，可比 diff 后合并 | https://github.com/stablyai/orca | 工具 | 待评估：先有验证脚本与并行纪律再考虑，防审查带宽被冲垮 |
| Alibaba Open Code Review | 确定性工程管分片与定位、Agent 只做判断，号称同模型 token 只要通用 Agent 的九分之一 | https://github.com/alibaba/open-code-review | 工具 | 待评估：省 token 的评审路线，核对语言支持与内网可用性 |
| safe-anything | 一条命令查代码漏洞、泄露密钥和 Agent 危险配置 | https://github.com/erkamyaman/safe-anything | 工具 | 待评估：与 Rust Anything 同作者，合并前安检候选 |
| CLI-Anything | 自动把任意软件包成结构化 CLI 让 Agent 调用 | https://github.com/HKUDS/CLI-Anything | 框架 | 待评估：竞品动态分析与自有工具 Agent 化，只对授权软件使用 |
| Chrome DevTools MCP | Chrome 官方 MCP，Agent 直接操控真实浏览器调试、截图、测性能 | https://github.com/ChromeDevTools/chrome-devtools-mcp | MCP | 待评估：动态分析与前端验证，官方实现优先 |
| OpenSRE | 读 CI 日志定位根因、把修复推到 PR 分支等人审 | https://github.com/Tracer-Cloud/opensre | 工具 | 待评估：只开 PR 不直合，符合评审规范 |
| dstack（pstack fork） | Lauren Tan 工程技能包的跨工具版：61 技能、22 playbook、25 原则，入口按任务路由，how/why/blast-radius 三件套带证据阶梯，另有验证技能生成器 | https://github.com/EvilIrving/prompts-can/tree/promptpaste/dstack | Skill 包 | 机制已试跑，整包未采用（2026-12-14，P1）。[试用记录](../docs/dstack-pilot.md) · MIT。不要整包安装（与 Matt Pocock、Addy Osmani 包重叠），只提取机制，详见[研究简报](../docs/research-dstack-2026-12-14.md)；其自治规则与本仓确认边界冲突，脚本未经安全审查不运行。注意与同名 GPU 编排项目无关 |
| Ponytail | 编码前先检查现有能力，减少重复实现 | [官方仓库](https://github.com/DietrichGebert/ponytail) | Skill/插件 | 暂缓（2026-12-14）。与已有流程重叠，未核实本仓增益。仅跟踪，不安装。[评估依据](../docs/research-ponytail-2026-12-14.md) |
| Craft Anything | 纯 Rust clean-room 引擎：Study→Build→Check→Ready，研究原版外部表现后独立实现再比对迭代，320 工具 CLI+MCP | https://github.com/storytold/craft-anything | 工具/MCP | 待评估（2026-12-14 登记，P1）：MIT/Apache-2.0 双许可，early alpha。只提取机制不整包，方案见 `docs/research-craft-anything-2026-12-14.md`；Codex 适配官方未在真实安装验证，320 工具面装前安全审查，Clean room 是工具层规则非 OS 沙箱 |
| Claude-BugHunter | 85 技能、16 命令，681 份 HackerOne 报告提炼 24 类漏洞模式，7 问验证关卡治假阳性 | https://github.com/elementalsouls/Claude-BugHunter | Skill 包 | 待评估（2026-12-14 登记，P1）：MIT，38,078 星（2026-12-14 核对）。只提取 7 问关卡与 24 类模式索引补强安全审计提示词，不整包安装、脚本不运行，方案见 `docs/research-claude-bughunter-2026-12-14.md`；含企业攻击链内容，只限自有/已授权资产 |

评估时重点核对：许可证、最近维护、脚本是否安全、是否要求外传样本、与内网环境的兼容性（离线可用性）。
