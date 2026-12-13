#!/usr/bin/env bash
# 检查 registry/upstreams.tsv 里登记的上游仓库是否有新提交。
# 只读查询登记的分支。五列旧记录默认跟踪 HEAD。
# 有更新时输出一行 UPDATE，退出码 1；全部无变化退出码 0；查询失败退出码 2。
set -uo pipefail
cd "$(dirname "$0")/.." || exit 2
tsv="registry/upstreams.tsv"
[[ -s "$tsv" ]] || { echo "Missing upstream registry" >&2; exit 2; }
changed=0
failed=0
while IFS=$'\t' read -r name repo recorded checked note ref; do
  case "$name" in ''|'#'*) continue;; esac
  ref=${ref:-HEAD}
  if ! head=$(git ls-remote "https://github.com/${repo}.git" "$ref" 2>/dev/null |
      awk -v ref="$ref" '$2 == ref {print $1}') || [[ ! "$head" =~ ^[0-9a-f]{40}$ ]]; then
    echo "FAIL   $name ($repo @ $ref) 查询失败"
    failed=1
  elif [ "$head" != "$recorded" ]; then
    echo "UPDATE $name ($repo @ $ref): ${recorded:0:7} -> ${head:0:7}（上次核对 $checked）"
    changed=1
  else
    echo "OK     $name ($repo @ $ref) 无变化 ${head:0:7}"
  fi
done < "$tsv"
[ "$failed" = 1 ] && exit 2
[ "$changed" = 1 ] && exit 1
exit 0
