#!/usr/bin/env bash
# 一键验证模板：复制到项目 scripts/verify.sh，按项目实际检查改。
# 原则：lint + 类型 + 相关测试，目标一分钟内；没有检查可跑时报错，不假绿。
set -u
fail=0
ran=0
run() { ran=1; echo "→ $*"; "$@" || fail=1; }

# Python
if [ -f pyproject.toml ] || [ -f requirements.txt ]; then
  py=""
  [ -f uv.lock ] && py="uv run"
  if grep -qs 'ruff' pyproject.toml && { [ -n "$py" ] || command -v ruff >/dev/null; }; then run $py ruff check .; fi
  if [ -d tests ] || [ -d test ]; then run $py pytest -q -x; fi
fi

# Node
if [ -f package.json ]; then
  if [ -f pnpm-lock.yaml ]; then pm="pnpm"; elif [ -f yarn.lock ]; then pm="yarn"; elif [ -f bun.lockb ]; then pm="bun"; else pm="npm"; fi
  grep -qs '"lint"' package.json && run $pm run lint
  grep -qs '"test"' package.json && run $pm test
fi

# Go / Rust
[ -f go.mod ] && { run go vet ./...; run go test ./...; }
[ -f Cargo.toml ] && run cargo test -q

if [ "$ran" = 0 ]; then
  echo "verify.sh: 未检测到任何检查，请按项目实际情况编辑 scripts/verify.sh" >&2
  exit 1
fi
exit $fail
