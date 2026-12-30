#!/usr/bin/env bash
# fail if a removed crate, or an endpoint only it used, is in the build.
#   checks/banned.sh [path to zed binary]
set -euo pipefail
[ $# -eq 0 ] || set -- "$(realpath "$1")"
cd "$(dirname "$0")/.."
bad=0
crates=$(cd zed && cargo tree --offline -p zed -e normal --prefix none --format '{p}' | cut -d' ' -f1 | sort -u)
banned=$(sed -nE 's#^crates/([^/]+)$#\1#p' remove.txt; printf '%s\n' livekit libwebrtc minidumper aws-sdk-bedrockruntime async-openai)
for crate in $banned; do
  if grep -qx "$crate" <<<"$crates"; then echo "banned crate: $crate"; bad=1; fi
done
echo "$(wc -l <<<"$crates") crates in the build"
if [ $# -gt 0 ]; then
  for text in telemetry.zed.dev /telemetry/events sentry.io api.anthropic.com api.openai.com \
    generativelanguage.googleapis.com api.githubcopilot.com; do
    if grep -qaF "$text" "$1"; then echo "banned text in $1: $text"; bad=1; fi
  done
  # the ssh protocol still has a field called livekit_room
  if LC_ALL=C grep -aoE 'livekit(_room)?' "$1" | grep -vx livekit_room >/dev/null; then
    echo "banned text in $1: livekit"; bad=1
  fi
fi
exit $bad
