#!/usr/bin/env bash
# 检查 registry/upstreams.tsv 里登记的上游仓库是否有新提交。
# 只读：用 git ls-remote 查 HEAD，不克隆、不执行上游任何代码、不花模型 token。
# 有更新时输出一行 UPDATE，退出码 1；全部无变化退出码 0；查询失败退出码 2。
set -u
cd "$(dirname "$0")/.." || exit 2
tsv="registry/upstreams.tsv"
[[ -s "$tsv" ]] || { echo "Missing upstream registry" >&2; exit 2; }
changed=0
failed=0
while IFS=$'\t' read -r name repo recorded checked note; do
  case "$name" in ''|'#'*) continue;; esac
  head=$(git ls-remote "https://github.com/${repo}.git" HEAD 2>/dev/null | awk '{print $1}')
  if [ -z "$head" ]; then
    echo "FAIL   $name ($repo) 查询失败"
    failed=1
  elif [ "$head" != "$recorded" ]; then
    echo "UPDATE $name ($repo): ${recorded:0:7} -> ${head:0:7}（上次核对 $checked）"
    changed=1
  else
    echo "OK     $name ($repo) 无变化 ${head:0:7}"
  fi
done < "$tsv"
[ "$failed" = 1 ] && exit 2
[ "$changed" = 1 ] && exit 1
exit 0
