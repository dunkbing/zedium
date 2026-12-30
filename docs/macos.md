# macOS release: handover

Goal: add `zedium-macos-aarch64.dmg` to the GitHub release. Linux is done by CI. Nothing here has been built or run on a Mac yet; the list below comes from reading the code.

## Setup

Needs Xcode with the macOS 26 SDK or newer, Rust through rustup, `cmake`, node (for `dmg-license`, unless it is dropped as below), and about 60 GB of free disk.

```bash
git clone https://github.com/dunkbing/zedium && cd zedium && ./prepare.sh
```

If Xcode was just installed, also run `xcodebuild -downloadComponent MetalToolchain`.

First get a plain build running, before any packaging:

```bash
./build.sh && target/release/zedium
```

## To do

Renames go in `tools/rename.py`, code changes are commits in `zed/` followed by `./export.sh`. Then run `./prepare.sh` again.

1. `script/bundle-mac` is still all Zed:
   - `--bin zed`, `target/.../release/zed`, `zed.dwarf` and `Contents/MacOS/zed` become `zedium`
   - `Zed-${arch_suffix}.dmg` becomes `zedium-macos-${arch_suffix}.dmg`. The updater looks for exactly this name
   - `hdiutil -volname Zed` becomes `Zedium`. The updater mounts the image and expects `Zedium/Zedium.app`
   - `IDENTITY` and `APPLE_NOTARIZATION_TEAM` are Zed's. Use your own or remove them
   - remove the `embedded.provisionprofile` copy. It belongs to Zed's team and does not match our app id
   - remove the `dmg-license` step. It shows Zed's terms of service
   - it uses `target/` directly, so do not set `CARGO_TARGET_DIR`
2. `crates/zed/resources/Document.icns` is Zed's logo. Make one from `icon/1024.png` with `iconutil`.
3. The app icon has no background. Check how macOS shows it in the Dock and Finder.

`crates/zed/Cargo.toml` already has the name `Zedium` and the id `io.github.dunkbing.Zedium`. The binary is `Contents/MacOS/zedium`, and `zed://` links are left to a normal Zed.

## Signing

- With an Apple Developer ID ($99 a year): sign and notarize, and it opens normally.
- Without: `bundle-mac` signs ad hoc. It works, but on first launch people must allow it in System Settings → Privacy & Security. Say so in the release notes.

Keep certificates and keys out of the repo.

## Build the DMG

```bash
source upstream.conf && export ZEDIUM_RELEASE_REPO && cd zed && script/bundle-mac
```

Without `ZEDIUM_RELEASE_REPO` the app never updates itself.

## Check before uploading

- It opens from the DMG and from `/Applications`, next to a running Zed, with the name and icon right in the menu bar, Dock and About window.
- Settings are in `~/.config/zedium`, and nothing is written to `~/.config/zed`.
- The `zedium` command opens files and folders (menu: install CLI).
- A language server and an extension install.
- `codesign --verify --deep --strict` passes on the app.
- `checks/banned.sh <path to Contents/MacOS/zedium>` finds nothing but `livekit` and `generativelanguage.googleapis.com`. Both are leftover names in the message format and default settings.
- Connections: `lsof -i -a -p <pid>` shows only `api.zed.dev` (extensions) and `api.github.com` (updates). `checks/idle.sh` is Linux only.

## Upload

```bash
gh release upload v1.34.0 zed/target/aarch64-apple-darwin/release/zedium-macos-aarch64.dmg
```

This works on a draft and on a published release. If the release is published without a DMG, a Mac build fails its update check until the DMG is there.

## Good to know

- The version of the app is Zed's, and the updater ignores anything after `1.34.0`. A second Zedium release on the same Zed version would not reach installed copies until this is changed.
- Never commit `zed/` or its `Cargo.lock`; cargo only trims it.
- Commit messages are short and lowercase.
