"""PostToolUse hook: reject the `else` keyword in project Python files.

Scans the whole project instead of the edited path, so files written through Bash are caught too.
Tokenizing keeps strings and comments that mention "else" from matching.
"""
import glob
import os
import sys
import tokenize

root = os.environ["CLAUDE_PROJECT_DIR"]
found = []
for path in sorted(glob.glob("**/*.py", root_dir=root, recursive=True)):  # skips dot-directories
    try:
        with open(os.path.join(root, path), "rb") as f:
            for token in tokenize.tokenize(f.readline):
                if token.type == tokenize.NAME and token.string == "else":
                    found.append(f"{path}:{token.start[0]}: {token.line.strip()}")
    except (tokenize.TokenError, SyntaxError):
        pass  # half-written file: matches before the error are kept

if found:
    print(
        "`else` is banned in this project (if/for/while/try else and ternaries). "
        "Use early returns or guard clauses. "
        "If the user wrote the line, tell them instead of rewriting it.",
        *found,
        sep="\n",
        file=sys.stderr,
    )
    sys.exit(2)
