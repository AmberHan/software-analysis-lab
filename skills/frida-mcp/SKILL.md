---
name: frida-mcp
description: Compare sanitized runtime observations from authorized Frida sessions with product claims. 整理已授权的运行时观测记录，核对功能行为与测试条件。
---

# 运行时观察复核 · Runtime evidence

只使用自有或明确授权的隔离测试记录。使用用户的语言。先确认版本、设备、测试范围和预期用户动作。若已有 [Frida MCP](https://github.com/fuzzmind/frida-mcp) 记录，使用脱敏事件摘要。若缺失，列出需要补充的观察条件。无需连接设备、注入脚本、读取内存或导出原始流量。

1. 用相对时间对齐用户动作、可见结果及已记录的事件类别。标明采样窗口、时钟误差和缺失区段，不保留账号、标识符或数据正文。
2. 比较同版本下的空闲基线和正常操作。记录重复次数、后台任务和观测工具可能带来的时间偏差。仅有时间重合时把因果关系标为待验证。
3. 分开列出直接观测、可替代解释和未覆盖条件。将静态线索与运行结果逐项对照，不把一次未观测到的行为推断为不存在。

Use sanitized observations from an authorized test. Compare a baseline with ordinary user actions, note sampling gaps and report timing uncertainty. Keep raw data private.
