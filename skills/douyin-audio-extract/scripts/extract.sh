#!/bin/bash
# Usage: extract.sh <douyin-share-url> [output-dir]
set -e
URL="$1"; OUT="${2:-.}"
TOOL=/tmp/dy-tool
[ -d "$TOOL" ] || git clone -q --depth 1 https://github.com/ga-ven/douyin-wx-video-download "$TOOL"
mkdir -p "$OUT" && cd "$OUT"
node "$TOOL/bin/cli.js" "$URL"
MP4=$(ls -t *.mp4 | head -1)
ffmpeg -y -v error -i "$MP4" -vn -c:a libmp3lame -b:a 192k "${MP4%.mp4}.mp3"
echo "video: $MP4"
echo "audio: ${MP4%.mp4}.mp3"
