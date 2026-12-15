# 安装包里能看出什么？ · Package inventory

[中文命令行指南](cli.zh-CN.md) · [English CLI guide](cli.md) · [上游版本检查](upstream-sync.md)

拿到一个已获授权的安装包，先确认它属于哪个应用、哪个版本，再看资源分布。`package` 在本地读取发布信息，无需安装目标应用、附加设备、配置账号或下载其他分析工具。

## 直接运行

在仓库根目录使用 Python 3.10 或以上版本。把路径换成自己的文件。

```powershell
python -m salab package "D:\Apps\demo.apk" --lang zh
python -m salab package "D:\Apps\demo.apk" --json -o package.json
python -m salab package "D:\Apps\demo.apk" --lang zh --bundle package-review
python -m salab verify package-review
```

首条命令直接预览。`-o` 只写新文件。`--bundle` 创建新目录，其中有报告、五列证据表和校验清单。包文件、媒体和应用代码不会复制进去。分享前仍要检查文件名、应用标识和版本是否适合公开。

| 输入 | 可读取的信息 | 需要留意 |
| --- | --- | --- |
| APK、AAR | Android 清单中的包名、版本、构建号、最低与目标 SDK、原生库架构 | 支持文本与二进制 XML。应用名称尝试读取默认字符串，不能解析时保留资源引用。AAR 可能没有完整的发布字段。 |
| APKS、XAPK | 子包数量、可确认的基础 APK 元数据 | 仅在找到一个明确的基础 APK 且大小不超过 64 MiB 时读取内层清单。资源统计仅指外层。 |
| IPA | 主应用名称、标识、版本、构建号、最低系统版本 | 支持 XML 和二进制 Info.plist，主应用不唯一时停止。 |
| MSIX、APPX | 标识、版本、架构、显示名、声明公司 | 来自 AppxManifest.xml，未展开语言资源。 |
| EXE | Windows PE 架构及可选版本信息 | Windows 上用系统版本 API 读取产品名、公司和版本。其他平台仅显示架构、大小与摘要。 |

所有格式提供文件大小和 SHA-256。归档按文件类型和路径汇总媒体、素材、资源、程序文件及其他内容，计数与声明字节数来自目录记录。清单上限 4 MiB，名称资源表上限 16 MiB，最多 10 万个文件。只读取所需条目，不解包到工作目录。

## 用一份真实公开样例复核

对 [Appium ApiDemos 6.0.18 发布版](https://github.com/appium/android-apidemos/releases/tag/v6.0.18) 实测，显示名为 `API Demos`，应用标识为 `io.appium.android.apis`，版本为 `6.0.18`，构建号为 `44`，最低和目标 SDK 分别为 `26`、`33`。文件大小为 5,606,635 字节。仓库只提交合成测试，未收录样本。

**如何用于竞品研究**　先用此报告确定版本。再用 [compare](automatic-analysis.md) 对比同版本的公开资料。包中存在图片或特定架构的库只能说明包含相应文件。功能是否开放、使用体验如何，仍需查阅资料或实际验证。这里不做反编译、程序执行或签名认证。

## English quick start

Run `python -m salab package "demo.apk"` for a local inventory. Use `--json -o package.json` for structured data or `--bundle package-review` for a new report directory. Run `python -m salab verify package-review` to check that handoff. Inspect file names and release fields before sharing.

APK and AAR use Android manifest fields and optional default string resources. APKS and XAPK identify the base APK when unambiguous and at most 64 MiB. IPA uses the main app's Info.plist. MSIX and APPX use AppxManifest.xml. EXE reports the Windows architecture and, on Windows, available version strings. Every result includes size and SHA-256. Archive totals use declared sizes at the outer level. Missing fields stay unknown. No application is launched and no files are extracted to disk. Metadata does not establish actual product behavior, publisher identity or signature validity.

[Android metadata](https://developer.android.com/tools/apkanalyzer) · [Apple bundle keys](https://developer.apple.com/library/archive/documentation/General/Reference/InfoPlistKeyReference/Articles/CoreFoundationKeys.html) · [Windows version information](https://learn.microsoft.com/en-us/windows/win32/api/winver/nf-winver-getfileversioninfow)
