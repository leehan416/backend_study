"""PostToolUse hook: keep harness documents small enough to load into context.

Main document (CLAUDE.md): 30 KB. Supporting documents (.claude/**/*.md, docs/**/*.md): 14 KB.
"""
import os
import sys
from pathlib import Path

KB = 1024
root = Path(os.environ["CLAUDE_PROJECT_DIR"])
limits = {root / "CLAUDE.md": 30 * KB}
for folder in (".claude", "docs"):
    limits.update(dict.fromkeys((root / folder).rglob("*.md"), 14 * KB))

found = [
    f"{path.relative_to(root)}: {path.stat().st_size} bytes (limit {limit})"
    for path, limit in sorted(limits.items())
    if path.is_file() and path.stat().st_size > limit
]
if found:
    print("Harness document over its size limit. Trim it or split it.", *found, sep="\n", file=sys.stderr)
    sys.exit(2)
