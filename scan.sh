#!/usr/bin/env bash
# usage: ./scan.sh "Course Folder Name"
course="$1"
for d in "$course"/*/starter; do
  echo
  echo "=== $d"
  grep -rnI -E "TODO|NotImplementedError|not implemented" "$d" \
    --exclude-dir=.venv --exclude-dir=__pycache__ \
    --exclude-dir=node_modules --exclude-dir="*.egg-info" \
    --exclude-dir=.pytest_cache \
    | head -40
  if [ -d "$d/tests" ]; then
    (cd "$d" && pytest tests -q 2>&1 | tail -3)
  fi
done
