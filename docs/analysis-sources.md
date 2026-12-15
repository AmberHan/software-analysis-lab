# 分析功能的开源调研与取舍 · 2026-12-15

[运行示例](automatic-analysis.md) · [模块导读](modules.md) · [采用记录](../registry/adopted.md)

本次要验证两件事。给定一个函数，能否找出应当一起复核的调用方？给定同一组产品材料，能否生成带出处的比较表，并保留相互矛盾的结论？

| 参考项目 | 值得借鉴的做法 | 本仓实现与限制 |
| --- | --- | --- |
| [Aider](https://github.com/Aider-AI/aider) · Apache-2.0 · [仓库地图设计](https://aider.chat/2023/10/22/repomap.html) | 用定义和引用组织阅读顺序 | 按不同直接调用方数量排序，列出可复核行号。没有复用其图排序算法或模型服务。 |
| [Pyan](https://github.com/Technologicat/pyan) · GPL-2.0 | 将 Python 模块依赖和符号关系分开 | [Python 解析器](../salab/python_graph.py)基于标准库独立实现两阶段绑定和直接调用解析。未复制代码，未安装该包。 |
| [TypeScript](https://github.com/microsoft/TypeScript) · Apache-2.0 · [编译器 API](https://github.com/microsoft/TypeScript/wiki/Using-the-Compiler-API) | 让编译器识别符号与导入别名 | [可选桥接程序](../salab/typescript.cjs)使用虚拟文件系统，测试版本 5.9.3。发行包不含编译器。移除参数即可只分析 Python。 |
| [Browserbase 竞品分析 Skill](https://github.com/browserbase/skills/blob/main/skills/competitor-analysis/SKILL.md) · 文件声明 MIT | 基准产品与竞品使用同一组维度，每个结果能追到来源 | [本地对比引擎](../salab/compare.py)用同一套规则生成矩阵和证据表。保留冲突、仅提及、计划中和未找到等状态，不依赖浏览器账号或外部模型。 |

以上参考自项目说明，未逐一运行第三方整套工具。直接使用的第三方分析程序仅为显式选择的 TypeScript 编译器。Python 静态图的已知难点还包括高阶函数及动态绑定，见独立研究 [PyCG](https://arxiv.org/abs/2103.00587)。

## 如何复查

- [源码测试](../tests/test_semantic.py)覆盖跨文件别名、参数遮蔽、递归、语法错误和反向影响路径。仅凭目录统计无法区分局部同名参数与导入函数。对动态调用保留未解析计数，调用图不保证完整。
- [竞品测试](../tests/test_compare.py)覆盖同义词、否定、疑问句、冲突、重复快照和交接包。例如，同一文件重复引用不会提高证据等级。内容不同的文件也可能来自同一原始来源，仍需人工检查。
- [三份虚构资料](../examples/compare)的预期结果是五项功能、十五格证据和一项离线模式冲突。公开网页采集有模拟响应测试，实际页面结构、网络可达性和内容许可需分别确认。
- 维护时优先补充误判反例。执行 `python -m unittest discover -s tests`。设置 `SALAB_TEST_TYPESCRIPT` 为可信 `typescript.js` 的绝对路径可启用可选编译器测试。无需新增定时同步或模型服务。
- 若需要回退，继续使用原有 `architecture`、`report` 和[七步人工复核](../prompts/README.md)。五列证据和交接包格式未变。
