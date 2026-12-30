#!/usr/bin/env bash
# write the commits made in zed/ back to patches/.
set -euo pipefail
cd "$(dirname "$0")"
root=$PWD
if [ -n "$(git -C zed status --porcelain -- . ':!Cargo.lock')" ]; then
  echo "zed/ has uncommitted changes: commit them first" >&2
  exit 1
fi
git -C zed merge-base --is-ancestor refs/zedium/base HEAD ||
  { echo "zed/ is not a prepared tree: run ./prepare.sh" >&2; exit 1; }
tmp=$(mktemp -d)
trap 'rm -r "$tmp"' EXIT
git -C zed format-patch -q --zero-commit --no-signature --no-numbered --full-index \
  --binary -o "$tmp" refs/zedium/base..HEAD
rm -f "$root"/patches/*.patch
find "$tmp" -name '*.patch' -exec mv -t "$root/patches" {} +
git -C zed update-ref refs/zedium/prepared HEAD
ls "$root/patches"
