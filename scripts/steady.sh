#!/usr/bin/env bash
# Installs for the GitHub workflows that cannot hang a daily Short: every try has a time limit, a stuck or failed try is
# stopped and started again (3 tries). On 2026-12-28 a silent `apt-get` stall froze the cut job for 31 minutes.
#   bash scripts/steady.sh apt ffmpeg libgl1        system packages (skipped when all are there already)
#   bash scripts/steady.sh 300 npx playwright ...   any command, at most 300 s a try
set -u
TRIES=3; PAUSE=${STEADY_PAUSE:-5}

unstick() {   # a stopped try can leave apt running as root, holding its lock
  [ "${CI:-}" = "true" ] || return 0
  sudo pkill -9 -x apt-get; sudo pkill -9 -x dpkg; sudo timeout -k 5 60 dpkg --configure -a >/dev/null 2>&1; true
}

steady() {
  local limit=$1 n code; shift
  for n in $(seq 1 $TRIES); do
    timeout -k 10 "$limit" "$@" && return 0
    code=$?
    echo "::warning::try $n of $TRIES failed (code $code, 124/137 = took over ${limit}s): $*"
    unstick
    [ "$n" -lt "$TRIES" ] && sleep "$PAUSE"
  done
  return "$code"
}

if [ "$1" = "apt" ]; then
  shift
  dpkg -s "$@" >/dev/null 2>&1 && { echo "already installed: $*"; exit 0; }
  OPT="-o Acquire::Retries=2 -o Acquire::http::Timeout=20 -o Acquire::https::Timeout=20 -o DPkg::Lock::Timeout=60"
  # sudo runs timeout itself, so the limit can stop apt (a root process)
  steady 200 sudo timeout -k 5 180 apt-get $OPT update -q || echo "::warning::package lists not refreshed, trying the install anyway"
  steady 320 sudo DEBIAN_FRONTEND=noninteractive timeout -k 5 300 apt-get $OPT install -y -q "$@"
else
  steady "$@"
fi
