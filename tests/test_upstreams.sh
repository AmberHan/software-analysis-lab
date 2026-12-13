#!/usr/bin/env bash
# Exercise the real checker and notifier with local Git/GitHub doubles.
set -euo pipefail
cd "$(dirname "$0")/.."
export first_repo
first_repo=$(awk -F '\t' '!/^#/ && NF {print $2; exit}' registry/upstreams.tsv)
git() {
  [[ "$1" == ls-remote ]] || return 1
  if [[ "$scenario" == failed || ( "$scenario" == mixed && "$2" == */"$first_repo".git ) ]]; then
    return 2
  fi
  if [[ "$scenario" == unchanged || "$scenario" == wrong-ref ]]; then
    # Simulate the fork changing its default branch independently of promptpaste.
    if [[ "$2" == */EvilIrving/prompts-can.git ]]; then
      if [[ "$3" != refs/heads/promptpaste ]]; then
        echo '1111111111111111111111111111111111111111 HEAD'
        return
      elif [[ "$scenario" == wrong-ref ]]; then
        echo '1111111111111111111111111111111111111111 refs/heads/unrelated'
        return
      fi
    fi
    awk -F '\t' -v url="$2" '"https://github.com/" $2 ".git" == url { print $3, ($6 ? $6 : "HEAD") }' registry/upstreams.tsv
  else
    echo "0000000000000000000000000000000000000000 $3"
  fi
}
gh() {
  case "$1 $2" in
    "issue list")
      [[ "$scenario" != list-error ]] || return 3
      if [[ "$scenario" == existing ]]; then echo 1; else echo 0; fi ;;
    "issue create")
      grep '^UPDATE ' >/dev/null || return 5
      [[ "$scenario" != create-error ]] || return 4
      echo 'created' ;;
    *) return 6 ;;
  esac
}
export -f git gh
# Never publish simulated data to the CI job summary.
unset GITHUB_STEP_SUMMARY
check() {
  export scenario=$1
  local code=0 log
  if [[ "$scenario" == existing ]]; then
    log=$(GITHUB_STEP_SUMMARY=/dev/stderr bash tools/notify-upstreams.sh 2>&1) || code=$?
    [[ "$log" == *'## 上游检查 / Upstream review'*$'\n'*'UPDATE '* ]] || {
      echo 'FAIL missing update summary for an existing issue' >&2
      exit 1
    }
  else
    log=$(bash tools/notify-upstreams.sh) || code=$?
  fi
  if [[ "$code" != "$2" || $(grep -c '^created$' <<< "$log") != "$3" ]]; then
    echo "FAIL $scenario ($code): $log" >&2
    exit 1
  fi
  echo "OK $scenario"
}
check unchanged 0 0
check wrong-ref 2 0
check updated 0 1
check existing 0 0
check failed 2 0
check mixed 2 1
check list-error 3 0
check create-error 4 0
