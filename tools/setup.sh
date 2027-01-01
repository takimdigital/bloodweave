#!/usr/bin/env bash
# Prepare BloodWeave on this machine: clone Bloodshot (dev, pinned commit) and run its setup.
#
# Usage:
#   ./tools/setup.sh
#   BLOODSHOT_DIR=/d/bw_deps/bloodshot ./tools/setup.sh
#
# Environment:
#   BLOODSHOT_DIR   where the engine checkout lives (default: $HOME/.bloodweave/bloodshot)
#   BLOODSHOT_REF   commit or tag to check out (default: the commit researched for this repo)
#   BLOODSHOT_URL   clone URL (default: https://github.com/anomalyco/bloodshot.git)
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENGINE="${BLOODSHOT_DIR:-$HOME/.bloodweave/bloodshot}"
REF="${BLOODSHOT_REF:-cecea40969d42a315b28e7c5cb88c9ad75d879b6}"
REPO_URL="${BLOODSHOT_URL:-https://github.com/anomalyco/bloodshot.git}"

say() { printf 'setup: %s\n' "$*"; }
fail() { printf 'setup: %s\n' "$*" >&2; exit 1; }

for tool in git curl tar; do
  command -v "$tool" >/dev/null 2>&1 || fail "missing required tool: $tool"
done

case "$(uname -s)" in
  MINGW*|MSYS*|CYGWIN*)
    say "Windows host (Git Bash): adding tools/win shim for mkdir -m"
    export PATH="$ROOT/tools/win:$PATH"
    if ! command -v clang >/dev/null 2>&1 && [ -z "${BLOOD_CC:-}" ]; then
      fail "clang not found. Install LLVM 22+ (winget install LLVM.LLVM), put clang.exe on PATH or set BLOOD_CC to its full path, then run setup again."
    fi
    ;;
  Darwin)
    command -v clang >/dev/null 2>&1 || fail "install the Xcode command line tools (xcode-select --install) first"
    ;;
  Linux)
    command -v clang >/dev/null 2>&1 || say "note: clang not found on PATH; Bloodshot setup reports what is missing"
    ;;
esac

if [ -d "$ENGINE/.git" ]; then
  say "engine checkout already present: $ENGINE"
else
  say "cloning $REPO_URL into $ENGINE"
  mkdir -p "$(dirname "$ENGINE")"
  git clone "$REPO_URL" "$ENGINE"
  git -C "$ENGINE" checkout "$REF"
fi

say "running Bloodshot setup (downloads the toolchain; can take several minutes)"
( cd "$ENGINE" && ./scripts/bloodshot setup )

say "engine ready: $ENGINE"
if [ -f "$ENGINE/target/win/env.sh" ]; then
  say "Windows helpers live in $ENGINE/target/win/env.sh; the bloodweave launcher sources it for you"
fi
say "next: BLOODSHOT_DIR=\"$ENGINE\" ./tools/bloodweave doctor"
