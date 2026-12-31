"""drop bindings to actions that belong to removed features.

zed refuses to start when a bundled keymap names an unknown action.
usage: prune_keymaps.py <zed dir>
"""
import pathlib
import re
import sys

NAMESPACES = """
acp agent agents_sidebar assistant channel_modal collab collab_panel edit_prediction feedback
journal notebook onboarding repl skill_creator zeta
""".split()
ACTION = rf'"(?:(?:{"|".join(NAMESPACES)})::\w+|editor::\w*EditPrediction|dev::(?:EditPredictionContext\w+|ToggleFpsOverlay|ResetFrameOverlayStats))"'
BINDING = re.compile(rf'^\s*"(?:[^"\\]|\\.)+":\s*(?:{ACTION}|\[\s*{ACTION}[^\n]*\]),?[^\n]*\n', re.M)
# a block left with nothing but comments in its bindings
EMPTY = re.compile(r'^  \{\n(?:    (?!"bindings")[^\n]*\n)*    "bindings": \{\n(?:\s*//[^\n]*\n)*    \},?\n  \},?\n', re.M)

dropped = 0
for path in sorted((pathlib.Path(sys.argv[1]) / "assets/keymaps").rglob("*.json")):
    text, count = BINDING.subn("", path.read_bytes().decode())
    left = re.search(rf"^(?!\s*//).*{ACTION}", text, re.M)
    if left:
        sys.exit(f"{path}: could not drop {left[0].strip()}")
    if count:
        path.write_bytes(EMPTY.sub("", text).encode())
        dropped += count
print(f"dropped {dropped} key bindings")
