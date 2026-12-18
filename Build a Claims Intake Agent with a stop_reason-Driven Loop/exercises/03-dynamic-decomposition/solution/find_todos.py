import re
from pathlib import Path

PATTERN = re.compile(r"TODO|NotImplementedError")
SKIP = {".venv", "venv", "__pycache__", "tests"}

total = 0
for path in sorted(Path(".").rglob("*.py")):
    if SKIP & set(path.parts) or path.name == "find_todos.py":
        continue
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    for n, s in enumerate(lines, 1):
        if PATTERN.search(s):
            print(f"{path}:{n}: {s.strip()}")
            total += 1

print(f"{total} item(s) found")
