---
name: ghidra-mcp
description: Interpret read-only Ghidra project evidence for authorized software comparisons. 核对 Ghidra 项目里的静态证据和版本差异。
---

# Ghidra 项目复核 · Static review

使用用户的语言。先确认样本授权、版本、哈希、项目副本、处理器和语言设置。优先利用已提供的脱敏结果。若已配置 [GhidraMCP](https://github.com/13bm/GhidraMCP)，仅在授权范围内查看现有分析结果。未连接时列出所缺的摘要，继续分析已有材料，不启动服务或改写项目。

- 对同一结论并列记录符号或模块、对应版本内的位置、引用关系和反例。区分导入符号、自动命名、人工标注及反编译器推断的类型。
- 跨版本对照时先匹配组件、行为和数据格式。地址、自动生成的名称、函数边界可能随编译设置改变。记录无法可靠匹配的条目。
- 报告只保留脱敏定位与独立表述。引用关系支持静态推断，实际启用状态要用同版本的授权观察验证。

Use an existing read-only project or sanitized exports. Compare equivalent components across builds, distinguish inferred types from observations and record uncertain matches. Keep code and project files private.
