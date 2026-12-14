---
name: douyin-audio-extract
description: Download a Douyin video from a share link and extract its audio/BGM, with beat analysis. 抖音分享链接下载视频、拆音频、拿背景音乐、分析鼓点节奏时使用；免登录走 App 客户端接口，yt-dlp 与浏览器为备选。
---

# 抖音视频下载与音频拆取

用户给抖音分享链接、要求下载视频/拆音频/拿 BGM/分析鼓点时用本技能。2026-12-15 实测通路，20 秒视频全程约 20 秒。

## 首选路线：App 客户端 Feed 接口（免登录）

开源项目 ga-ven/douyin-wx-video-download（MIT，零依赖 Node）调抖音 App 客户端 Feed 接口（aweme.snssdk.com/aweme/v1/feed/），免 cookie、免签名、无水印、多档位。网页版接口要 a_bogus 签名、分享页已不带数据、老 iteminfo 接口已下线，三条旧路都不要试。

```bash
# 首次：克隆工具（或用本技能 scripts/extract.sh 自动处理）
git clone --depth 1 https://github.com/ga-ven/douyin-wx-video-download /tmp/dy-tool
cd <输出目录> && node /tmp/dy-tool/bin/cli.js "https://v.douyin.com/xxxx/"
```

输出文件名含作者、标题、视频 ID；记下标题、作者、时长。下载后改名为 ASCII 名再处理，避免中文/emoji 文件名坑。

## 拆音频与鼓点

```bash
ffmpeg -y -i video.mp4 -vn -c:a libmp3lame -b:a 192k audio.mp3
ffmpeg -y -i video.mp4 -vn -c:a pcm_s16le audio.wav   # 分析用
ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,r_frame_rate -show_entries format=duration -of default=noprint_wrappers=1 video.mp4
```

鼓点初筛用 Python + numpy：10ms hop 能量包络、差分取峰（间隔 >120ms）。只作节奏结构参考（铺垫/快切段/留白/收尾），精确卡帧再上 librosa 或人工听。

## 失败时的备选顺序

1. yt-dlp：`yt-dlp --no-check-certificate <链接>`。抖音提取器常报 403 需 fresh cookies，成功率低，只作备选。
2. 浏览器打开分享页拿 video 直链：慢、可能遇登录墙。
3. 让用户直接发视频文件。

## 边界

- 只下用户给的公开链接，不批量抓取、不绕登录与付费内容。
- 拆出的 BGM 原样公开发布可能被平台识别为同款音频，提醒用户换曲或生成同节奏替代；自用/学习不限。
- 不把下载的视频/音频提交进公开仓库；真实案例只进私有仓。
