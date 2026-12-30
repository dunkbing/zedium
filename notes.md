Zed 1.34.0 without telemetry, AI and collaboration.

Linux (x86_64, glibc 2.35 or newer) and macOS (12 or newer, Apple silicon):

```bash
curl -fsSL https://raw.githubusercontent.com/dunkbing/zedium/main/install.sh | sh
```

On macOS you can also open `zedium-macos-aarch64.dmg` and drag Zedium to Applications.

Windows (10 or newer, x86_64): run `zedium-windows-x86_64.exe`. It is not signed, so Windows may warn about an unknown publisher: choose "More info", then "Run anyway".

It installs next to a normal Zed and keeps its own settings in `~/.config/zedium` (`%APPDATA%\Zedium` on Windows). To bring yours over, copy `settings.json` and `keymap.json` from `~/.config/zed` (`%APPDATA%\Zed`). Shortcuts to removed features show a warning.

Updates come from this page and, on Linux, need `rsync`.
