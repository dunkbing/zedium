"""drop workspace members and dependencies whose crate directory is gone,
and shared dependencies that no crate uses anymore.

edits Cargo.toml files line by line, so comments and order survive.
usage: prune_workspace.py <zed dir>
"""
import pathlib
import re
import sys

# [patch.crates-io] entries that only removed crates needed. not worked out from
# the unused dependencies: a patch can also be for a dependency of a dependency.
PATCHES = {"crash-context", "libwebrtc", "livekit", "webrtc-sys", "windows-capture"}

root = pathlib.Path(sys.argv[1])
manifest = root / "Cargo.toml"
gone = set()
out = []
for line in manifest.read_bytes().decode().splitlines(keepends=True):
    member = re.match(r'\s*"((?:crates|tooling)/[^"*]+)",?\s*$', line)
    if member and not (root / member[1]).is_dir():
        continue
    dep = re.match(r'([\w-]+)\s*=\s*\{.*\bpath\s*=\s*"((?:crates|tooling)/[^"]+)"', line)
    if dep and not (root / dep[2]).is_dir():
        gone.add(dep[1])
        continue
    out.append(line)


def prune(lines):
    """remove `dep.workspace = true` and `dep = {...}` lines, and per-package profiles."""
    kept, skipping, section = [], False, ""
    for line in lines:
        section = line.strip() if line.startswith("[") else section
        if skipping:
            skipping = not re.search(r"\}\s*$", line)
            continue
        key = re.match(r"([\w-]+)(?:\.workspace)?\s*=\s*(.*)$", line)
        # a feature may share its name with a crate: keep it, it just enables nothing
        if key and key[1] in gone and section != "[features]":
            skipping = key[2].startswith("{") and "}" not in key[2]
            continue
        # feature lists: "agent/test-support" or "dep:agent"
        feature = re.match(r'\s+"(?:dep:([\w-]+)|([\w-]+)/[\w-]+)",?\s*$', line)
        if feature and (feature[1] or feature[2]) in gone:
            continue
        kept.append(re.sub(
            r'"(?:dep:([\w-]+)|([\w-]+)/[\w-]+)",?\s*',
            lambda m: "" if (m[1] or m[2]) in gone else m[0], line) if "= [" in line else line)
    return kept


for path in sorted(root.glob("crates/*/Cargo.toml")) + sorted(root.glob("tooling/*/Cargo.toml")):
    before = path.read_bytes().decode()
    after = "".join(prune(before.splitlines(keepends=True)))
    if after != before:
        path.write_bytes(after.encode())

used = set()
for path in root.glob("*/*/Cargo.toml"):
    for line in path.read_bytes().decode().splitlines():
        key = re.match(r"(?:\[.*dependencies\.)?([\w-]+)(?:\]|\s*=|\.workspace)", line)
        if key:
            used.add(key[1])

kept, skipping, section, unused, patches = [], False, "", 0, set()
for line in prune(out):
    section = line.strip() if line.startswith("[") else section
    if skipping:
        skipping = not re.match(r"[\]}]", line)
        continue
    key = re.match(r"([\w-]+)\s*=\s*(.*)$", line)
    if key and section == "[workspace.dependencies]" and key[1] not in used:
        unused += 1
        skipping = key[2].count("{") > key[2].count("}")
        continue
    if key and section == "[patch.crates-io]" and key[1] in PATCHES:
        patches.add(key[1])
        continue
    kept.append(line)
if patches != PATCHES:
    sys.exit(f"no such patch in Cargo.toml: {', '.join(sorted(PATCHES - patches))}")
manifest.write_bytes("".join(kept).encode())
print(f"dropped {len(gone)} crates and {unused} unused dependencies from the workspace")
