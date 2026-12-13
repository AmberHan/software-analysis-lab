# 竞品分析提示词

[English](README.en.md) · [首页](../README.zh-CN.md) · [示例](../cases/filtered-export.zh-CN.md)

每次复制一段，替换输入，只提供已授权且脱敏的材料。用[证据日志](../templates/evidence-log.md)在各阶段之间传递结论。只有文档和截图时，完成 00、01 后可直接进入 05、06。

| 步骤 | 要回答的问题 | 产出 |
| --- | --- | --- |
| [00 立项与边界](00-intake.md) | 哪些内容有权分析？ | 范围与待确认事项 |
| [01 功能盘点](01-feature-inventory.md) | 用户能在什么条件下完成哪些操作？ | 功能清单 |
| [02 静态分析](02-static-analysis.md) | 文件和配置能支持哪些判断？ | 结构线索与待验证项 |
| [03 动态分析](03-dynamic-analysis.md) | 正常使用时实际发生了什么？ | 可复现的观察记录 |
| [04 接口与协议](04-network-api-analysis.md) | 数据如何交换，哪些格式需要兼容？ | 数据模型与兼容性约束 |
| [05 对比与借鉴](05-comparison-and-adoption.md) | 借鉴、换方式实现、暂缓还是放弃？ | 决策矩阵 |
| [06 报告复核](06-report-review.md) | 哪些推断影响决策但仍缺证据？ | [分析报告](../templates/case-report.md)修订清单 |

另有两个独立的团队维护工具，可按需使用：[07 Agent 文本审计](07-agent-text-audit.md) · [08 安全审计](08-security-audit.md)。
