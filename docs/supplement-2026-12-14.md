# 2026-12-14 资讯补充说明（供复核）

从 AI 资讯动态 340 条中，按「对当前项目有增益」筛选补充。当前项目指：大型内网项目维护、竞品分析与逆向、项目接手规范、software-analysis-lab 本身。

## 筛选规范（Vibe Coding 纪律）

- 规格先行、小步可审：只登记候选与规范，不整包安装、不直接引入生产；
- 验证决定完成：宣称数字（省 99% 上下文、token 九分之一等）一律标注待实测；
- 结构而非提示词：优先能转成脚本、钩子、检查的机制；
- 安全边界：第三方 Skill/MCP 先安全审查，样本与密钥不外传，竞品只借鉴思想不复制资产；
- 成本意识：重叠工具二选一，描述占上下文预算的宁少勿滥；
- 上游同步：登记的开源项目全部加入 `registry/upstreams.tsv`，GitHub Actions 每周检查。

## 本次补充

规范类（已写入仓库）：

- `docs/extension-selection.md`：规则/Skill/Hook/MCP/Plugin 选型，判据「指导还是强制」，含 MCP Skill 四步法；
- `docs/skill-evaluation.md` 新增对照实验与反事实验证（ASSAY 思路）。

候选类（只登记待评估，见 `registry/candidates.md`）：

- 安全：Cloudflare Security Audit Skill、safe-anything；
- 省 token：Context Mode、Alibaba Open Code Review；
- 架构可视化：Archify / GitDiagram（二选一）；
- 并行编排：Orca（先有验证与纪律再考虑）；
- 动态分析：CLI-Anything、Chrome DevTools MCP；
- CI 修复：OpenSRE（只开 PR 不直合）。

## 明确不补充

- 与已装技能重叠的大包（如整包 Agent Skills、ECC）：只评估独有部分；
- 纯模型发布、娱乐与音视频生成：与当前项目无关；
- 需要生产凭据或绕过访问控制的工具：违反安全边界；
- 宣称无法核实且无官方来源的项目：等证据再登记。

## 待人工决定

1. Archify 与 GitDiagram 试哪个；
2. Context Mode 是否值得实测（先看丢信息风险）；
3. Orca 是否引入，还是只用现有 worktree 纪律。
