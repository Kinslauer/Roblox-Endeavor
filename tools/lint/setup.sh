#!/usr/bin/env bash
# Fetches the pinned code-check tools into /home/user/scratch-lint (outside the repo) when they are missing.
# selene 0.30.0 (lint), StyLua 2.6.0 (format), luau-lsp 1.70.1 (type check) + its Roblox type definitions.
set -euo pipefail
DIR="${LINT_TOOLS:-/home/user/scratch-lint}"
mkdir -p "$DIR"
cd "$DIR"
get() { # name url
	[ -x "$DIR/$1" ] && return 0
	curl -sSLfo "$1.zip" "$2"
	unzip -oq "$1.zip" "$1" && rm -f "$1.zip"
	chmod +x "$1"
}
get selene https://github.com/Kampfkarren/selene/releases/download/0.30.0/selene-0.30.0-linux.zip
get stylua https://github.com/JohnnyMorganz/StyLua/releases/download/v2.6.0/stylua-linux-x86_64.zip
get luau-lsp https://github.com/JohnnyMorganz/luau-lsp/releases/download/1.70.1/luau-lsp-linux-x86_64.zip
[ -s globalTypes.d.luau ] || curl -sSLfo globalTypes.d.luau https://raw.githubusercontent.com/JohnnyMorganz/luau-lsp/1.70.1/scripts/globalTypes.d.luau
echo "lint tools in $DIR"
