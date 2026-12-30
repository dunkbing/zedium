#!/usr/bin/env bash
# start zed headless with a fresh profile, leave it idle, then report memory,
# threads and every network address it tried to reach. linux only.
#   checks/idle.sh <zed binary> [seconds] [paths to open]
# needs xvfb-run, strace and a vulkan driver (mesa's lavapipe will do).
set -euo pipefail
cd_to=$(dirname "$(realpath "$0")")/..
bin=$(realpath "$1") seconds=${2:-30}
home=$(mktemp -d)
pid= proxy=
trap 'kill $pid $proxy 2>/dev/null; wait 2>/dev/null; rm -rf "$home"' EXIT
mkdir -p "$home/run" && chmod 700 "$home/run"
open=()
for path in "${@:3}"; do open+=("$(realpath "$path")"); done
cd "$cd_to"

touch "$home/hosts"
python3 -I checks/refuse_proxy.py "$home/hosts" >"$home/port" &
proxy=$!
until [ -s "$home/port" ]; do sleep 0.1; done
url=http://127.0.0.1:$(cat "$home/port")

env -u WAYLAND_DISPLAY HOME="$home" XDG_RUNTIME_DIR="$home/run" XDG_CONFIG_HOME= XDG_DATA_HOME= \
  XDG_CACHE_HOME= XDG_STATE_HOME= \
  HTTP_PROXY=$url HTTPS_PROXY=$url http_proxy=$url https_proxy=$url ALL_PROXY=$url all_proxy=$url NO_PROXY= no_proxy= \
  ZED_ALLOW_EMULATED_GPU=1 ZED_ALLOW_ROOT=true \
  xvfb-run -a strace -f -qq -e trace=connect,sendto -e signal=none -o "$home/net" \
  "$bin" --user-data-dir "$home/data" ${open[@]+"${open[@]}"} >"$home/out" 2>&1 &
pid=$!
sleep "$seconds"
zed=$(pgrep -f -- "^$bin .*$home/data" | head -1) ||
  { echo "zed did not stay up:"; tail -30 "$home/out"; exit 1; }
awk '/^(Rss|Pss|Private_Dirty|Anonymous):/ { printf "%-15s %6.1f MB\n", $1, $2 / 1024 }' "/proc/$zed/smaps_rollup"
echo "threads         $(ls "/proc/$zed/task" | wc -l)"
echo "hosts asked for:"
sort "$home/hosts" | uniq -c | grep . || echo "  none"
echo "connections around the proxy:"
grep -oE 'sin6?_port=htons\([0-9]+\).*(inet_addr\("[^"]+"|inet_pton\(AF_INET6, "[^"]+")' "$home/net" | grep -v '"127\.0\.0\.1"' |
  sort | uniq -c || echo "  none"
kill "$zed"
