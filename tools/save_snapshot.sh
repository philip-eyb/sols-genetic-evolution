#!/usr/bin/env bash
set -euo pipefail
level="${1:-patch}"
msg="${2:-dna: snapshot update}"
repo="$(cd "$(dirname "$0")/.." && pwd)"
cd "$repo"
python3 tools/validate_dna.py
if command -v pwsh >/dev/null 2>&1; then
  pwsh -NoLogo -NoProfile -ExecutionPolicy Bypass -File tools/bump_version.ps1 -level "$level"
else
  powershell -ExecutionPolicy Bypass -File tools/bump_version.ps1 -level "$level" || true
fi
ver=$(python3 - <<'PY'
import json
print(json.load(open("dna/sols_dna_v0_1.json","r",encoding="utf-8"))["metadata"]["version"])
PY
)
git add dna/ runtime/ tools/ README.md .gitignore .gitattributes .gitmessage .github/
git commit -m "$msg (v$ver)"
git tag "v$ver"
echo "Committed and tagged v$ver"
