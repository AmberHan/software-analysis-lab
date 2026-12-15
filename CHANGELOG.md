# Changelog · 更新记录

## Unreleased · 未发布

- [Local updates](docs/cli.md#local-updates) add Skill previews, opt-in sync and offline rollback. / 新增[本地更新](docs/cli.zh-CN.md#本地更新)，可检查、订阅、同步和回退 Skill，也可同时快进项目源码。

- [Package inventory](docs/packages.md) reads local app metadata and exports reports without launching the app. / 新增 `package`，支持 Android、iOS 和 Windows 的八种文件格式。

- [Automated analysis](docs/automatic-analysis.md) adds `semantic` for Python and optional JS/TS source graphs, plus `compare` for evidence-linked product comparisons. / 新增源码调用关系与影响分析，以及从产品资料到决策建议、证据表和交接包的自动对比。

- Split the architecture template into a [code analysis map](templates/en/architecture-map.md) here and a [project handoff map](docs/maintenance.md) in the standards repository. / 本仓保留[代码分析地图](templates/architecture-map.md)，接手地图在规范仓库维护。
- Documented [how we apply Vibe Coding Standards](CONTRIBUTING.md#maintenance-workflow) and added the CLI smoke check to CI. / 明确[本仓维护流程](CONTRIBUTING.zh-CN.md#本仓维护流程)，持续集成增加命令行冒烟验证。

- Project maintenance guides and templates moved to [Vibe Coding Standards](https://github.com/AmberHan/vibe-coding-standards). Existing CLI commands and profiles still work. / 项目维护与协作规范已迁至独立仓库，原命令和配置保持兼容。见[迁移说明](docs/maintenance.md)。

- Export [offline handoffs](docs/cli.md#offline-handoffs) with `report --bundle` and check received files with `verify`. / 增加[离线交接包](docs/cli.zh-CN.md#离线交接)导出和接收校验。

## 0.1.0 · 2026-12-14

First local version of the CLI. Install from the checkout with `python -m pip install .`. / 首个命令行版本，可从本地仓库安装。

- Added [salab](docs/cli.md) with four offline commands, UTF-8 output and evidence validation. / 新增[四个离线命令](docs/cli.zh-CN.md)、UTF-8 输出和证据校验。
- Added bilingual handoffs, a [worked maintenance case](examples/upstream/README.md) and reusable templates. / 新增双语交接指南、[真实维护案例](examples/upstream/README.zh-CN.md)和常用模板。
- Fixed false successes in weekly notifications and added seven regression scenarios. / 修复每周通知失败仍返回成功的问题，覆盖七种场景。
- Validate new main-branch commit titles alongside PR titles. / 增加主分支新增提交标题检查，保留 PR 标题检查。

[Roadmap / 路线图](ROADMAP.md) · [License / 许可](LICENSE)
