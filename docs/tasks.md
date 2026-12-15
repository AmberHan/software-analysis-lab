# 你在做哪件事？ · What are you working on?

[中文首页](../README.zh-CN.md) · [English home](../README.md) · [全部文档 / Documentation](README.md)

选一行，打开对应语言的指南。每个链接下面都写了完成后应该能回答的问题。

Pick a guide in your language. Use the question below each link to check your work.

| 任务 / Task | 简体中文 | English |
| --- | --- | --- |
| 接手项目 / Handoff | [第一周指南](../playbooks/project-takeover/README.md)<br>哪个版本跑通了？哪些步骤还没试？ | [First week](../playbooks/project-takeover/README.en.md)<br>Which revision worked? What remains untested? |
| 修复缺陷 / Bug fix | [改前三问](../templates/change-review.md)<br>用同一份输入，修复前后各得到了什么？哪条测试能防止问题重现？ | [Change review](../templates/change-review.md)<br>What changed for the same input? Which test would catch a regression? |
| 重构 / Refactor | [写下改动范围](../templates/task-spec.md)<br>哪些输出和副作用必须保持不变？如何对照检查？ | [Define the change](../templates/en/task-spec.md)<br>Which outputs and side effects must stay the same? How will you compare them? |
| 对比产品 / Product comparison | [分步分析提示词](../prompts/README.md)<br>获准查看的材料里，哪些能支持你的判断？还有什么没试过？ | [Analysis prompts](../prompts/README.en.md)<br>Which authorized observations support the comparison? What haven't you tried? |
| 分享前复核 / Safety review | [授权和脱敏指南](compliance-and-safety.md)<br>哪些内容可以公开？是否已去掉私人信息？ | [Responsible use](compliance-and-safety.en.md)<br>What can you publish? Have you removed private details? |

## 让同事也能复查 · Make the check repeatable

想看看一次检查怎么记录？先看[本仓库的验证样例](../examples/verify-salab/SKILL.md)和[实际结果](dstack-pilot.md)，再用[空白模板](../templates/verify-skill.md)写下你的命令和预期输出。

Compare the [verification example](../examples/verify-salab/SKILL.md) with its [recorded results](dstack-pilot.md). Use the [blank template](../templates/verify-skill.md) to document your commands and expected output.
