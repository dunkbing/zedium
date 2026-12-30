"""drop workspace members and dependencies whose crate directory is gone.

edits Cargo.toml files line by line, so comments and order survive.
usage: prune_workspace.py <zed dir>
"""
import pathlib
import re
import sys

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


manifest.write_bytes("".join(prune(out)).encode())
for path in sorted(root.glob("crates/*/Cargo.toml")) + sorted(root.glob("tooling/*/Cargo.toml")):
    before = path.read_bytes().decode()
    after = "".join(prune(before.splitlines(keepends=True)))
    if after != before:
        path.write_bytes(after.encode())
print(f"dropped {len(gone)} crates from the workspace")
