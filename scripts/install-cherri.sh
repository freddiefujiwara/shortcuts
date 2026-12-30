#!/usr/bin/env bash
set -euo pipefail
# The upstream 2.4.0 app-ID validator rejects Viber's valid two-part ID.
# Build the pinned compiler with a narrow alias; leave other validation intact.
dest="${1:?Usage: install-cherri.sh OUTPUT_DIRECTORY}"
mkdir -p "$dest"
dest="$(cd "$dest" && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
git clone --depth 1 --branch v2.4.0 https://github.com/electrikmilk/cherri.git "$tmp/cherri"
cd "$tmp/cherri"
test "$(git rev-parse HEAD)" = 2afd41f96988ca4a20aa0afcbf763251e4b20fb7
python3 - <<'PY'
from pathlib import Path
p = Path("actions_std.go")
s = p.read_text()
needle = 'appIds = map[string]string{'
assert s.count(needle) == 1
p.write_text(s.replace(needle, needle + '\n\t\t"com.viber": "com.viber",', 1))
PY
go build -o "$dest/cherri" .
"$dest/cherri" --version
