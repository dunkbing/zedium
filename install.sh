#!/usr/bin/env sh
set -eu

# Downloads zedium from https://github.com/dunkbing/zedium/releases and installs
# it into ~/.local/ on Linux or /Applications on macOS. Made after Zed's install.sh.
# Set ZEDIUM_VERSION to install another version than the latest, e.g. 1.34.0.

releases="https://github.com/dunkbing/zedium/releases"

main() {
    platform="$(uname -s)"
    arch="$(uname -m)"
    version="${ZEDIUM_VERSION:-latest}"

    case "$platform-$arch" in
        Linux-x86_64)
            platform="linux"
            asset="zedium-linux-x86_64.tar.gz"
            ;;
        Darwin-arm64)
            platform="macos"
            asset="zedium-macos-aarch64.dmg"
            ;;
        *)
            echo "There is no zedium build for $platform $arch"
            exit 1
            ;;
    esac

    if [ "$version" = "latest" ]; then
        url="$releases/latest/download/$asset"
    else
        url="$releases/download/v${version#v}/$asset"
    fi

    temp="$(mktemp -d "${TMPDIR:-/tmp}/zedium-XXXXXX")"
    trap 'rm -rf "$temp"' EXIT

    if [ -n "${ZEDIUM_BUNDLE_PATH:-}" ]; then
        cp "$ZEDIUM_BUNDLE_PATH" "$temp/$asset"
    else
        echo "Downloading zedium version: $version"
        if command -v curl >/dev/null 2>&1; then
            curl -fL "$url" -o "$temp/$asset"
        elif command -v wget >/dev/null 2>&1; then
            wget -O "$temp/$asset" "$url"
        else
            echo "Could not find 'curl' or 'wget' in your path"
            exit 1
        fi
    fi

    "$platform"

    if [ "$(command -v zedium)" = "$HOME/.local/bin/zedium" ]; then
        echo "Zedium has been installed. Run with 'zedium'"
    else
        echo "To run zedium from your terminal, you must add ~/.local/bin to your PATH"
        echo "Run:"

        case "${SHELL:-}" in
            *zsh)
                echo "   echo 'export PATH=\$HOME/.local/bin:\$PATH' >> ~/.zshrc"
                echo "   source ~/.zshrc"
                ;;
            *fish)
                echo "   fish_add_path -U $HOME/.local/bin"
                ;;
            *)
                echo "   echo 'export PATH=\$HOME/.local/bin:\$PATH' >> ~/.bashrc"
                echo "   source ~/.bashrc"
                ;;
        esac

        echo "To run zedium now, '~/.local/bin/zedium'"
    fi
}

linux() {
    app="$HOME/.local/zedium.app"

    # Unpack first, so that a broken download leaves the installed one alone
    tar -xzf "$temp/$asset" -C "$temp"
    mkdir -p "$HOME/.local/bin" "$HOME/.local/share/applications"
    rm -rf "$app"
    mv "$temp/zedium.app" "$app"

    if command -v ldd >/dev/null 2>&1; then
        missing="$(ldd "$app/libexec/zedium-editor" 2>/dev/null | sed -n 's/^[[:space:]]*\(.*\) => not found$/\1/p')"
        if [ -n "$missing" ]; then
            echo "Warning: your system is missing libraries that zedium needs:"
            echo "$missing" | sed 's/^/    /'
            echo "Install them with your package manager, or zedium will fail to start."
        fi
    fi

    # Link the binary
    ln -sf "$app/bin/zedium" "$HOME/.local/bin/zedium"

    # Add it to the applications menu
    desktop_file="$HOME/.local/share/applications/io.github.dunkbing.Zedium.desktop"
    cp "$app/share/applications/io.github.dunkbing.Zedium.desktop" "$desktop_file"
    sed -i "s|Icon=zedium|Icon=$app/share/icons/hicolor/512x512/apps/zedium.png|g" "$desktop_file"
    sed -i "s|Exec=zedium|Exec=$app/bin/zedium|g" "$desktop_file"
}

macos() {
    app="/Applications/Zedium.app"
    hdiutil attach -quiet -nobrowse "$temp/$asset" -mountpoint "$temp/mount"
    echo "Installing Zedium.app"
    rm -rf "$app"
    ditto "$temp/mount/Zedium.app" "$app"
    hdiutil detach -quiet "$temp/mount"

    # Link the binary
    mkdir -p "$HOME/.local/bin"
    ln -sf "$app/Contents/MacOS/cli" "$HOME/.local/bin/zedium"
}

main
