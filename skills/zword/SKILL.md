---
name: zword
description: Review Zword native binary summaries and confidence across authorized releases. 复核原生软件的 Zword 静态摘要、完整性和跨版本可比性。
---

# 原生文件证据 · Native artifact review

在授权范围内，用用户的语言核对 [Zword](https://github.com/sai2fast/zword) 的只读摘要。已有工具输出时先确认版本、文件哈希、架构和分析覆盖范围。缺少工具时按现有文件清单报告，不运行样本或自动安装工具。

- 先说明文件格式、架构和模块边界。区分文件偏移和虚拟地址，每个定位注明所属版本。对多架构发布包分别记录各架构结果。
- 区分直接读取的元数据和工具推断。保留 complete 或 partial 等原始覆盖标记，明确缺失的模块或范围。完整性标记本身不能证明推断正确。
- 对影响产品决策的关键结论，优先对照独立静态摘要或授权功能观察。编译优化、资源打包和调试符号变化都可能解释差异。
- 交付脱敏的版本对照表，逐行写明观察、定位、推断、反例和下一项核对。不要复制代码、原始字节或受保护资产。

Keep architecture and address conventions explicit. Separate metadata from inferred behavior, preserve partial coverage and corroborate decision-critical claims with an independent source.
