# 能力货架：候选工具与 Skill

> 本目录不内置第三方代码和二进制。已纳入[按需技能库](../docs/cli.zh-CN.md#按需技能库)的逆向指南无需另行评审。征得用户同意后按[固定版本](../salab/skill_cache.py)下载文本，工具及服务独立配置。其余候选沿用[筛选标准](../docs/skill-evaluation.md)，版本跟踪见 [upstreams.tsv](upstreams.tsv)。
>
> 更新机制：[upstreams.tsv](upstreams.tsv) 里每条登记的上游由 GitHub Actions 每周日 20:30（北京时间）自动只读检查（`upstream-check` 工作流），有新提交自动开 Issue 待人工确认是否吸收；也可随时在 Actions 页手动触发，或本地跑 `bash tools/check-upstreams.sh`。新登记条目只要写进 upstreams.tsv 就自动纳入检查，无需改工作流。

## 代码逆向与反编译

| 名称 | 用途 | 来源 | 许可证/边界 | 评审状态 | 加载方式 |
|---|---|---|---|---|---|
| Zword | 面向 AI Agent 的反编译引擎，CLI + MCP，输出带字节证据与 complete/partial 状态的伪 C，适合快速分诊 | https://github.com/sai2fast/zword | Apache-2.0；项目很新、基准为作者自测，关键结论用 Ghidra/IDA 交叉验证 | 本仓指南已加入，已实测（2026-12-13）：inspect /bin/ls 0.018s、decompile main 0.29s | `salab skill fetch zword` |
| claude-reverse-engineering-skill | 给 Claude Code/Codex 的逆向工作流 Skill：识别文件、选已装工具、无头反编译、梳理网络面、带地址出报告 | https://github.com/EncidXVII/claude-reverse-engineering-skill | Apache-2.0 | 上游指南已加入 | `salab skill fetch reverse-engineering` |
| REA (Reverse Engineer Anything) | 一个 MCP 覆盖二进制、应用与运行时行为逆向，强调从喜欢的功能追到二进制层 | https://github.com/morluto/rea | MIT（2026-12-18 核实）；深层反编译依赖 Hopper/Ghidra/IDA 等外部工具，商业工具须自备合法授权 | 上游指南已加入 | `salab skill fetch rea` |
| GhidraMCP | 把 Ghidra 静态分析能力暴露给 Agent 的 MCP 服务 | https://github.com/13bm/GhidraMCP | Apache-2.0；依赖本地 Ghidra | 本仓指南已加入 | `salab skill fetch ghidra-mcp` |
| frida-mcp | Frida 动态分析 MCP：会话、脚本注入、进程与内存观察，跨平台 | https://github.com/fuzzmind/frida-mcp | MIT；注入类工具仅限自有/已授权目标 | 本仓指南已加入 | `salab skill fetch frida-mcp` |
| CLI-Anything | 自动把任意软件包成结构化 CLI 让 Agent 调用 | https://github.com/HKUDS/CLI-Anything | Apache-2.0；只对授权软件使用 | 上游指南已加入 | `salab skill fetch cli-anything` |

## 竞品分析与结构可视化

| 名称 | 用途 | 来源 | 许可证/边界 | 评审状态 | 加载方式 |
|---|---|---|---|---|---|
| Archify | 本地 Skill 把想法、计划或代码库变成可交互架构图，节点钉提交、带耦合诊断 | https://github.com/tt-a1i/archify | Apache-2.0；本地运行，代码不出机器 | 上游指南已加入 | `salab skill fetch archify` |
| GitDiagram | 在线服务把公开 GitHub 仓库变成可交互架构图，改链接即用，带一分钟讲解视频 | https://github.com/ahmedkhaleel2004/gitdiagram | MIT；私有仓库需交 token 给第三方，禁止这样用 | 待评估：公开竞品快速分诊 | 在线使用或 MCP，不安装；自托管门槛高不考虑 |
| Craft Anything | clean-room 研究原版外部表现、重建、逐项比对，320 个工具，CLI/MCP | https://github.com/storytold/craft-anything | Apache-2.0；仅自有/已授权目标，alpha 版 | 暂缓（M-003）：现有证据格式已覆盖；Study 已试跑（2026-12-18，clean-room 抓取成功，Check 需已有重建版）。[试填记录](../docs/research-craft-anything-2026-12-14.md) | 官方预编译包外部运行，走 MCP 会话 |
| Chrome DevTools MCP | Chrome 官方 MCP，Agent 直接操控真实浏览器调试、截图、测性能 | https://github.com/ChromeDevTools/chrome-devtools-mcp | Apache-2.0 | 上游指南已加入 | `salab skill fetch chrome-devtools-mcp` |

## 安全审计

| 名称 | 用途 | 来源 | 许可证/边界 | 评审状态 | 加载方式 |
|---|---|---|---|---|---|
| Shannon | AI 渗透测试：读源码找攻击面并真实利用证明漏洞，No exploit, no report | https://github.com/KeygraphHQ/shannon | AGPL-3.0 与本仓 MIT 不兼容，禁止复制代码，只借机制；依赖 Docker 与模型 Key、会真改删数据，仅限自有/已授权测试环境 | 待评估（2026-12-17 登记，M-005）：与 Claude-BugHunter 合并评估，未实测；[试跑验收清单](../docs/research-shannon-trial-checklist-2026-12-18.md)已备（2026-12-18） | 不安装、不自建利用引擎；候选落法为只读攻击面清单 + SARIF 导入标 A 级 |
| Claude-BugHunter | 84 个挖洞技能、24 类漏洞模式、7 问验证关卡 | https://github.com/elementalsouls/Claude-BugHunter | MIT；含企业攻击链内容，仅限自有/已授权资产 | 2026-12-18 起与 Shannon M-005 合并再评估：只评估提取 7 问关卡与 24 类索引，不整包安装。[研究记录](../docs/research-claude-bughunter-2026-12-14.md) | 不整包安装；提取机制改写 |
| Cloudflare Security Audit Skill | 安全审计候选 | [官方仓库](https://github.com/cloudflare/security-audit-skill) | 未核实，加载前查 | 本轮不采用：厂商自测不足以说明本仓增益。[研究记录](../docs/research-cloudflare-security-audit-2026-12-14.md) | 不加载，仅上游观察 |
| ARTEX | 自托管多 Agent 自主渗透测试：规划器拆意图、工人跑真实工具，发现绑定资产与 HTTP 流量证据，双图审计轨迹，带范围/审批/预算刹车 | https://github.com/BaaRai/ARTEX | AGPL-3.0，只借机制不抄代码；仅限自有/已授权环境 | 待评估（2026-12-18 登记）：并入 Shannon/BugHunter M-005 合并评估，未实测 | 不安装；候选落法为证据绑定与刹车机制借鉴 |
| Decepticon | 自主红队 Agent：16 个专职 Agent 按杀伤链分工、每目标干净上下文，含漏洞研究五段流水线（扫描→检测→双通道验证→PoC→补丁）与 REA/Ghidra 逆向集成 | https://github.com/BitterSecurity/Decepticon | Apache-2.0；含遥测说明（TELEMETRY.md），加载前查；仅限自有/已授权目标，自带授权安全门 | 待评估（2026-12-18 登记）：并入 Shannon/BugHunter/ARTEX M-005 合并评估，未实测 | 不安装；候选落法为验证关卡与分工机制借鉴 |
| safe-anything | 一条命令查代码漏洞、泄露密钥和 Agent 危险配置 | https://github.com/erkamyaman/safe-anything | 未核实，加载前查；与 Rust Anything 同作者 | 待评估：合并前安检候选 | 评审通过后外部运行 |

## 产品规划与工程流程

| 名称 | 用途 | 来源 | 许可证/边界 | 评审状态 | 加载方式 |
|---|---|---|---|---|---|
| Addy Osmani Agent Skills | 26 个生产级工程技能覆盖定义/规划/构建/验证/评审/上线，带验证门与反合理化表 | https://github.com/addyosmani/agent-skills | MIT；与已装 Matt Pocock 技能大面积重叠，不要整包安装 | 待评估：5 个独有技能已对照（2026-12-18），约束棘轮与废弃迁移已提取进 vibe 规范，其余不装 | 不整包安装；只提取机制 |
| dstack（pstack fork） | 61 技能、22 playbook、25 原则，入口按任务路由，how/why/blast-radius 带证据阶梯 | https://github.com/EvilIrving/prompts-can/tree/promptpaste/dstack | MIT；自治规则与本仓确认边界冲突，脚本未经安全审查不运行；与同名 GPU 编排项目无关 | 机制已试跑，整包未采用（2026-12-14）。[试用记录](../docs/dstack-pilot.md) | 不安装，只提取机制 |
| Ponytail | 编码前先检查现有能力，减少重复实现 | [官方仓库](https://github.com/DietrichGebert/ponytail) | 未核实，加载前查 | 暂缓（2026-12-14）：与已有流程重叠，未核实本仓增益；极简约束已写入 vibe 全局规则。[评估依据](../docs/research-ponytail-2026-12-14.md) | 不安装，仅跟踪 |
| Rust Anything | 把应用逐个函数移植到 Rust 并用录制回放验收：record 原行为、diff/gate 比对、enable/disable 可切回 | https://github.com/erkamyaman/rust-anything | MIT、本地运行无遥测；官方战绩需注意 fallback 与跳过项口径 | 待评估（2026-12-13 登记）：record/gate 模式可推广为老项目重构的特征测试门禁 | 评审通过后外部运行 |
| Alibaba Open Code Review | 确定性工程管分片与定位、Agent 只做判断，号称同模型 token 只要通用 Agent 的九分之一 | https://github.com/alibaba/open-code-review | 未核实，加载前查 | 待评估：省 token 的评审路线，核对语言支持与内网可用性 | 评审通过后外部运行 |
| nanolize | NVIDIA 开源：用现有编码 Agent 把仓库重写瘦身成 nano 版，保留行为、削减 token | https://github.com/NVlabs/nanolize | 未核实，加载前查 | 待评估（2026-12-18 登记）：与接手维护/老项目瘦身相关，先核行为保留的验收方式 | 评审通过后外部运行 |
| OpenSRE | 读 CI 日志定位根因、把修复推到 PR 分支等人审 | https://github.com/Tracer-Cloud/opensre | 未核实，加载前查；只开 PR 不直合 | 待评估 | 评审通过后外部运行 |

## Agent 基础设施

| 名称 | 用途 | 来源 | 许可证/边界 | 评审状态 | 加载方式 |
|---|---|---|---|---|---|
| Context Mode | 本地插件让工具输出不再塞满上下文，号称上下文用量减少 99% | https://github.com/mksglu/context-mode | 未核实，加载前查 | 待评估：宣称需实测，重点看是否丢关键信息、与现有工具是否冲突 | 评审通过后装插件 |
| Orca | 多 Agent 并排编排器，各占一个 git worktree，可比 diff 后合并 | https://github.com/stablyai/orca | 未核实，加载前查 | 待评估：先有验证脚本与并行纪律再考虑，防审查带宽被冲垮 | 评审通过后外部运行 |

评估时重点核对：许可证、最近维护、脚本是否安全、是否要求外传样本、与内网环境的兼容性（离线可用性）。
