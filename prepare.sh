#!/usr/bin/env bash
# fetch pinned zed into zed/, then apply removals, stubs and patches.
#   ./prepare.sh           full prepare
#   ./prepare.sh --stock   pristine upstream, for baseline builds
set -euo pipefail
cd "$(dirname "$0")"
root=$PWD
source ./upstream.conf

if [ ! -e zed/.git ]; then
  git init -q zed
  git -C zed remote add origin "$ZED_REPO"
fi

# an interrupted run left only generated changes behind
if git -C zed rev-parse -q --verify refs/zedium/preparing >/dev/null; then
  git -C zed am --abort 2>/dev/null || true
  git -C zed reset -q --hard
  git -C zed clean -fdq
  git -C zed checkout -q --detach "$ZED_COMMIT"
  git -C zed update-ref -d refs/zedium/prepared
  git -C zed update-ref -d refs/zedium/preparing
fi

# never throw away work that has not been exported
if git -C zed rev-parse -q --verify HEAD >/dev/null; then
  if [ -n "$(git -C zed status --porcelain -- . ':!Cargo.lock')" ]; then
    echo "zed/ has uncommitted changes: commit and run ./export.sh, or discard them" >&2
    exit 1
  fi
  if git -C zed rev-parse -q --verify refs/zedium/prepared >/dev/null &&
     [ -n "$(git -C zed rev-list refs/zedium/prepared..HEAD)" ]; then
    echo "zed/ has commits that are not in patches/: run ./export.sh first" >&2
    exit 1
  fi
fi

if ! git -C zed cat-file -e "$ZED_COMMIT^{commit}" 2>/dev/null; then
  git -C zed fetch -q --depth 1 origin "refs/tags/$ZED_TAG"
fi
# tags can be moved, the commit can not
git -C zed checkout -q --detach "$ZED_COMMIT"
git -C zed update-ref -d refs/zedium/prepared
if [ "${1:-}" = --stock ]; then
  echo "stock $ZED_TAG ready in zed/"
  exit 0
fi

export GIT_AUTHOR_NAME=zedium GIT_AUTHOR_EMAIL=zedium@localhost
export GIT_COMMITTER_NAME=zedium GIT_COMMITTER_EMAIL=zedium@localhost

git -C zed update-ref refs/zedium/preparing HEAD

# 1. delete crates and files, and drop deleted crates from the workspace
while read -r path; do
  case "$path" in ''|'#'*) continue ;; esac
  [ -e "zed/$path" ] || { echo "remove.txt: not in upstream: $path" >&2; exit 1; }
  rm -r "zed/$path"
done < remove.txt
python3 -I tools/prune_workspace.py zed
python3 -I tools/prune_keymaps.py zed
python3 -I tools/rename.py zed
for channel in "" -dev -nightly -preview; do
  cp icon/512.png "zed/crates/zed/resources/app-icon$channel.png"
  cp icon/1024.png "zed/crates/zed/resources/app-icon$channel@2x.png"
  cp icon/zedium.ico "zed/crates/zed/resources/windows/app-icon$channel.ico"
done
cp icon/Document.icns zed/crates/zed/resources/Document.icns
cp icon/logo.svg zed/assets/images/zed_logo.svg

# 2. swap crates for stubs with the same name and the same api
for stub in stubs/*/; do
  name=$(basename "$stub")
  [ -d "zed/crates/$name" ] || { echo "stubs: upstream has no crate: $name" >&2; exit 1; }
  rm -r "zed/crates/$name"
  cp -r "$stub" "zed/crates/$name"
done
git -C zed add -A
git -C zed commit -q --no-verify --allow-empty -m "zedium: removals and stubs"
git -C zed update-ref refs/zedium/base HEAD

# 3. patches, in order
shopt -s nullglob
patches=("$root"/patches/*.patch)
if [ ${#patches[@]} -gt 0 ]; then
  if ! git -C zed am -q --3way "${patches[@]}"; then
    # keep the conflict: resolving it by hand is real work, not leftovers
    git -C zed update-ref -d refs/zedium/preparing
    echo "patch conflict: fix it in zed/, 'git am --continue', then ./export.sh" >&2
    exit 1
  fi
fi
git -C zed update-ref refs/zedium/prepared HEAD
git -C zed update-ref -d refs/zedium/preparing
echo "zedium on $ZED_TAG ready in zed/ (${#patches[@]} patches)"
