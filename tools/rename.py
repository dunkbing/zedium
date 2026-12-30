"""call the app zedium, so that it installs and runs next to a normal zed.

kept on purpose: `.zed/` project settings, `zed://` links and `~/.zed_server`
on ssh hosts, which are shared formats. usage: rename.py <zed dir>
"""
import pathlib
import re
import sys

APP_ID = "io.github.dunkbing.Zedium"
# the word in visible text, but not in names of others or of windows/macos files
WORD = (r"\bZed\b(?! Industries| AI\b|\.exe|\.dmg)", "Zedium")
EXE = (r"\bZed\.exe\b", "Zedium.exe")
IDS = (r"\bdev\.zed\.Zed\b", APP_ID)
EDITOR = (r"\bzed-editor\b", "zedium-editor")

EDITS = {
    "crates/paths/src/paths.rs": [(r'(APP_NAME: &str = )"Zed"', r'\1"Zedium"')],
    "crates/release_channel/src/lib.rs": [IDS, ("ZedIndustries\\.Zed", "Zedium"), ("Zed-Editor-", "Zedium-Editor-"), WORD],
    "crates/zed/Cargo.toml": [IDS, (r'(default-run = |\[\[bin\]\]\nname = )"zed"', r'\1"zedium"'), (r'(\nname = )"Zed\b', r'\1"Zedium'),
        # leave zed:// links to a normal zed
        (r'osx_url_schemes = \["zed"\]\n', "")],
    "crates/zed/resources/info/Permissions.plist": [WORD],
    "crates/zed/resources/info/DocumentTypes.plist": [WORD],
    "crates/util/src/util.rs": [(r"\bZed( as root|\.\n       It is)", r"Zedium\1")],
    "crates/system_specs/src/system_specs.rs": [('"Zed: v', '"Zedium: v')],
    "crates/managed_resources/src/managed_resources.rs": [("permission for Zed ", "permission for Zedium ")],
    "crates/debugger_ui/src/session/running.rs": [("Zed cannot determine", "Zedium cannot determine")],
    "crates/zed/src/main.rs": [(r"dev\.zed\.Oops", APP_ID + ".Oops"), WORD],
    "crates/zed/src/zed.rs": [WORD],
    "crates/zed/src/watcher_debug.rs": [WORD],
    "crates/zed/src/zed/app_menus.rs": [WORD],
    "crates/zed/src/zed/move_to_applications.rs": [WORD],
    # a different port too, or a running zed would look like a running zedium
    "crates/zed/src/zed/mac_only_instance.rs": [WORD, (r"\b43737\b", "45737")],
    "crates/title_bar/src/application_menu.rs": [WORD],
    "crates/workspace/src/notifications.rs": [WORD],
    "crates/workspace/src/welcome.rs": [WORD],
    "crates/workspace/src/workspace.rs": [WORD],
    "crates/extensions_ui/src/extensions_ui.rs": [WORD],
    "crates/extensions_ui/src/components/extension_card.rs": [WORD],
    "crates/recent_projects/src/remote_servers.rs": [WORD],
    "crates/settings_ui/src/settings_ui.rs": [WORD],
    "crates/settings_ui/src/page_data.rs": [WORD],
    "crates/install_cli/src/install_cli_binary.rs": [WORD, ("/usr/local/bin/zed\\b", "/usr/local/bin/zedium"), ("`zed`", "`zedium`")],
    "crates/auto_update/src/auto_update.rs": [
        EDITOR, (r'"zed\{\}\.app"', '"zedium{}.app"'), ("zed-auto-update", "zedium-auto-update"), EXE, WORD],
    "crates/auto_update_helper/src/auto_update_helper.rs": [EXE, WORD],
    "crates/auto_update_helper/src/appx.rs": [("ZedIndustries\\.Zed", "Zedium")],
    "crates/auto_update_helper/src/dialog.rs": [WORD],
    "crates/auto_update_helper/src/updater.rs": [EXE, (r"(\bbin(?:/|\\\\?))zed\b", r"\1zedium"), WORD],
    "crates/explorer_command/src/explorer_command.rs": [EXE],
    "crates/windows_resources/src/windows_resources.rs": [('"CompanyName", "Zed Industries, Inc\\.', '"CompanyName", "Zedium'), (r'"Zed\b', '"Zedium')],
    "crates/cli/src/main.rs": [
        IDS, EDITOR, WORD, EXE, (r"\./zed\.exe", "./zedium.exe"), ("Contents/MacOS/zed\\b", "Contents/MacOS/zedium"), (r'"\./zed"', '"./zedium"'), (r"\.\./lib/zed/", "../lib/zedium/"),
        (r'(    name = |once\(OsString::from\(|join\("bin"\)\.join\()"zed"', r'\1"zedium"'),
        (r'"zed (--existing|--classic|<path>)"', r'"zedium \1"')],
    "crates/zed/resources/zed.desktop.in": [
        ("Comment=.*", "Comment=A fast code editor"), ("Keywords=zed;", "Keywords=zedium;zed;"),
        # leave zed:// links to a normal zed
        ("x-scheme-handler/zed;", "")],
    "script/bundle-linux": [
        IDS, EDITOR, (r"--bin zed\b", "--bin zedium"), (r"release/zed\b", "release/zedium"),
        (r"/zed\$suffix\.app", "/zedium$suffix.app"), (r'"zed\$suffix\.app"', '"zedium$suffix.app"'),
        (r"bin/zed\b", "bin/zedium"), (r"apps/zed\.png", "apps/zedium.png"),
        (r'(APP_CLI|APP_ICON)="zed"', r'\1="zedium"'), (r'APP_NAME="Zed\b', 'APP_NAME="Zedium'),
        (r"zed-linux-\$\{arch\}", "zedium-linux-${arch}")],
    "script/bundle-mac": [
        (r"--bin zed\b", "--bin zedium"), (r"(\$\{target_dir\}|Contents/MacOS)/zed\b", r"\1/zedium"),
        (r"Zed-\$\{arch_suffix\}", "zedium-macos-${arch_suffix}"), (r"-volname Zed\b", "-volname Zedium")],
    "script/uninstall.sh": [
        IDS, WORD, (r"\.local/zed\b", ".local/zedium"), (r"\.local/bin/zed\b", ".local/bin/zedium"),
        (r"\.local/share/zed/zed-", ".local/share/zedium/zed-"), (r"\.local/share/zed\b", ".local/share/zedium"),
        (r"\.config/zed\b", ".config/zedium"),
        # a normal zed uses it too
        (r"\n *rm -rf \$HOME/\.zed_server\n", "\n")],
}

for name, edits in EDITS.items():
    path = pathlib.Path(sys.argv[1]) / name
    text = path.read_bytes().decode()
    for pattern, new in edits:
        text, count = re.subn(pattern, new, text)
        if not count and pattern != WORD[0]:
            sys.exit(f"{name}: nothing matches {pattern}")
    path.write_bytes(text.encode())
print(f"renamed the app in {len(EDITS)} files")
