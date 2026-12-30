#!/usr/bin/env bash
# release build of the prepared tree. extra arguments go to cargo.
set -euo pipefail
cd "$(dirname "$0")"
source ./upstream.conf
export ZEDIUM_RELEASE_REPO CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target}"
# upstream defaults to the dev channel, which never updates
export RELEASE_CHANNEL="${RELEASE_CHANNEL:-stable}"
cd zed
exec cargo build --release -p zed -p cli "$@"
