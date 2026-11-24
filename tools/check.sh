#!/usr/bin/env bash
# The code checks, run before every publish (tools/publish.sh calls this; SKIP_CHECKS=1 skips it).
#   1. luau-compile: every script parses.
#   2. selene (tools/lint/selene.toml): lint errors fail; warnings are counted only.
#   3. luau-lsp: type check both places against the Roblox API; a finding not in tools/lint/luau-baseline.txt fails.
#   4. StyLua (stylua.toml): reports files that are not formatted; never fails (the tree is not mass-formatted yet).
# Usage: tools/check.sh [--update-baseline]
# Tools: tools/lint/setup.sh fetches selene, StyLua and luau-lsp into /home/user/scratch-lint; luau-compile comes from
# /home/user/scratch-luau, Rojo from /home/user/scratch-rojo (CLAUDE.md "How to work").
set -uo pipefail
cd "$(dirname "$0")/.."
LINT="${LINT_TOOLS:-/home/user/scratch-lint}"
LUAU="${LUAU_TOOLS:-/home/user/scratch-luau}"
ROJO="${ROJO:-/home/user/scratch-rojo/rojo}"
[ -x "$LINT/luau-lsp" ] && [ -x "$LINT/selene" ] && [ -x "$LINT/stylua" ] || tools/lint/setup.sh >/dev/null || { echo "check: could not fetch the lint tools"; exit 1; }
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
fail=0

# 1. parse
bad=0
while IFS= read -r f; do
	if ! "$LUAU/luau-compile" --text "$f" >/dev/null 2>"$tmp/compile.txt"; then
		echo "PARSE  $f: $(head -1 "$tmp/compile.txt")"; bad=1
	fi
done < <(find src -name '*.lua' -o -name '*.luau')
[ $bad = 0 ] && echo "parse: ok" || fail=1

# 2. lint
(cd tools/lint && "$LINT/selene" --display-style quiet ../../src) > "$tmp/selene.txt" 2>&1
if grep -q "error\[" "$tmp/selene.txt"; then
	grep "error\[" "$tmp/selene.txt"; fail=1
fi
echo "lint: $(grep -c 'error\[' "$tmp/selene.txt") errors, $(grep -c 'warning\[' "$tmp/selene.txt") warnings"

# 3. types (both places: each project's sourcemap resolves its own requires)
"$ROJO" sourcemap default.project.json -o "$tmp/endeavor.json" >/dev/null
"$ROJO" sourcemap war.project.json -o "$tmp/front.json" >/dev/null
"$LINT/luau-lsp" analyze --sourcemap="$tmp/endeavor.json" --definitions="$LINT/globalTypes.d.luau" --ignore="**/ProfileStore.lua" \
	src/shared src/common src/server src/client src/character > "$tmp/lsp_endeavor.txt" 2>&1
"$LINT/luau-lsp" analyze --sourcemap="$tmp/front.json" --definitions="$LINT/globalTypes.d.luau" --ignore="**/ProfileStore.lua" \
	src/war src/common src/shared src/character > "$tmp/lsp_front.txt" 2>&1
if [ "${1:-}" = "--update-baseline" ]; then
	python3 tools/lint/lsp_baseline.py update "$tmp/lsp_endeavor.txt" "$tmp/lsp_front.txt"
else
	python3 tools/lint/lsp_baseline.py check "$tmp/lsp_endeavor.txt" "$tmp/lsp_front.txt" || fail=1
fi

# 4. format (report only)
"$LINT/stylua" --check src --glob '!**/ProfileStore.lua' > "$tmp/stylua.txt" 2>&1
echo "format: $(grep -c '^Diff in' "$tmp/stylua.txt") files differ from stylua.toml (report only; format a file with: $LINT/stylua <file>)"

[ $fail = 0 ] && echo "CHECKS PASSED" || echo "CHECKS FAILED"
exit $fail
