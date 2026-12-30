Zed 1.34.0 without telemetry, AI and collaboration.

Linux x86_64, glibc 2.35 or newer (Ubuntu 22.04, Debian 12, Fedora 36 and later).

```bash
mkdir -p ~/.local/bin && tar -xzf zedium-linux-x86_64.tar.gz -C ~/.local && ln -sf ~/.local/zedium.app/bin/zedium ~/.local/bin/zedium
```

macOS 12 or newer on Apple silicon: open `zedium-macos-aarch64.dmg` and drag Zedium to Applications.

It installs next to a normal Zed and keeps its own settings in `~/.config/zedium`. To bring yours over, copy `settings.json` and `keymap.json` from `~/.config/zed`. Shortcuts to removed features show a warning.

Updates come from this page and, on Linux, need `rsync`.
