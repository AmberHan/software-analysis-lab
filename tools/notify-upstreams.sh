#!/usr/bin/env bash
# Run the read-only check, report updates even on partial failure, then fail CI.
set -euo pipefail
cd "$(dirname "$0")/.."
status=0
output=$(bash tools/check-upstreams.sh) || status=$?
printf '%s\n' "$output"

# An earlier Issue may still be open. Keep this run's complete results visible.
if [[ -n "${GITHUB_STEP_SUMMARY:-}" ]]; then
  printf '## 上游检查 / Upstream review\n\n```text\n%s\n```\n' "$output" >> "$GITHUB_STEP_SUMMARY"
fi

if grep -q '^UPDATE ' <<< "$output"; then
  title='上游开源项目有更新，待人工确认是否吸收'
  existing=$(gh issue list --state open --search "$title in:title" --json number --jq 'length')
  [[ "$existing" =~ ^[0-9]+$ ]] || { echo 'Unexpected issue count' >&2; exit 1; }
  if [[ "$existing" == 0 ]]; then
    printf '请按 docs/upstream-sync.md 复核，查询失败的项目需重试。后续变化见 Actions → upstream-check 最新运行摘要。\n\n```text\n%s\n```\n' "$output" |
      gh issue create --title "$title" --body-file -
  else
    echo '已有未关闭的同名 Issue，跳过创建。'
  fi
elif [[ "$status" == 1 ]]; then
  echo 'Missing update records' >&2
  exit 1
fi

if [[ "$status" != 0 && "$status" != 1 ]]; then
  exit "$status"
fi
