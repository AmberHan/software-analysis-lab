# 你想弄清什么？ · Choose an analysis task

[中文首页](../README.zh-CN.md) · [English home](../README.md) · [全部文档 / Documentation](README.md)

从最接近你手头问题的一行开始。每项下面的问题可以用来复查分析结果。

Pick a guide in your language. Use the question below each link to review your findings.

| 任务 / Task | 简体中文 | English |
| --- | --- | --- |
| 竞品分析 / Product comparison | [分步分析提示词](../prompts/README.md)<br>用户在什么条件下能完成操作？ | [Analysis prompts](../prompts/README.en.md)<br>When can the user complete the task? |
| 代码分析 / Code analysis | [从目录找入口](cli.zh-CN.md)<br>哪些文件值得打开？哪些行为还要运行测试确认？ | [Map the codebase](cli.md)<br>Which files should you read and what needs a test? |
| 证据复核 / Evidence review | [通知漏发复盘](../examples/upstream/README.zh-CN.md)<br>模拟结果能证明什么？还有哪些条件没测？ | [Notification case](../examples/upstream/README.md)<br>What did the simulation establish? What remains untested? |
| 产品决策 / Product decisions | [决策报告](../templates/case-report.md)<br>什么值得做，什么暂缓，如何验收？ | [Decision report](../templates/en/case-report.md)<br>What should we build or defer? How will we test it? |
| 分享前复核 / Sharing | [授权和脱敏指南](compliance-and-safety.md)<br>哪些内容可以公开？是否已去掉私人信息？ | [Responsible use](compliance-and-safety.en.md)<br>What can you publish? Have you removed private details? |

## 让同事也能复查 · Make the check repeatable

对照[验证样例](../examples/verify-salab/SKILL.md)和[实际结果](dstack-pilot.md)，记录命令、预期输出和未测项。团队维护与评审规范见 [Vibe Coding Standards](maintenance.md)。

Compare the [verification example](../examples/verify-salab/SKILL.md) with its [results](dstack-pilot.md). Record commands, expected outputs and skipped checks. For project maintenance and review, see [Vibe Coding Standards](maintenance.md).
