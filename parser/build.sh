#!/usr/bin/env bash
# Build the demo parser for the browser: viewer/parser/demoparser2.js + demoparser2_bg.wasm.
#
# Run from Git Bash:   bash parser/build.sh            (uses the pinned parser version)
#                      bash parser/build.sh <commit>   (try another demoparser commit)
#
# Needs Rust (rustup, any host) with the wasm32-unknown-unknown target:
#   rustup target add wasm32-unknown-unknown
# Everything else (parser source, wasm-bindgen) is downloaded into parser/.work (not committed).
set -euo pipefail

# demoparser2 (https://github.com/LaihoE/demoparser) version we build and tested against.
COMMIT="${1:-0f587c692e781d9aa4244660025c62d70e86d045}"

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(dirname "$HERE")"
WORK="$HERE/.work"
SRC="$WORK/demoparser"
OUT="$ROOT/viewer/parser"
export PATH="$HOME/.cargo/bin:$PATH"
mkdir -p "$WORK" "$OUT"

if [ ! -d "$SRC/.git" ]; then
  git clone -q https://github.com/LaihoE/demoparser "$SRC"
fi
git -C "$SRC" fetch -q origin
git -C "$SRC" checkout -q --force "$COMMIT"
git -C "$SRC" clean -qfd src

# Our changes to the upstream code, in parser/patches/browser.patch:
# 1. csgoproto/build.rs does nothing: the generated protobuf code is already in the repository,
#    and regenerating it needs Valve's latest .proto files plus protoc (fails on Windows).
# 2. std::time::Instant -> web_time::Instant: the std clock panics in browsers ("unreachable").
# 3. wasm parseGrenades rewritten to match the Python parse_grenades (it returned player rows),
#    plus optional ticks and struct_of_arrays arguments.
# After editing the source in parser/.work/demoparser, refresh the patch with:
#   git -C parser/.work/demoparser diff > parser/patches/browser.patch
git -C "$SRC" apply --whitespace=nowarn "$HERE/patches/browser.patch"

(cd "$SRC/src/wasm" && cargo build --release --target wasm32-unknown-unknown)

# wasm-bindgen must be the exact version the parser was built with
WBV="$(grep -A1 'name = "wasm-bindgen"$' "$SRC/src/wasm/Cargo.lock" | sed -n 's/version = "\(.*\)"/\1/p')"
WB="$WORK/wasm-bindgen-$WBV"
if [ ! -x "$WB/wasm-bindgen.exe" ] && [ ! -x "$WB/wasm-bindgen" ]; then
  case "$(uname -s)" in
    MINGW*|MSYS*|CYGWIN*) T="x86_64-pc-windows-msvc" ;;
    Darwin) T="$( [ "$(uname -m)" = arm64 ] && echo aarch64-apple-darwin || echo x86_64-apple-darwin)" ;;
    *) T="x86_64-unknown-linux-musl" ;;
  esac
  mkdir -p "$WB"
  curl -sSfL "https://github.com/rustwasm/wasm-bindgen/releases/download/$WBV/wasm-bindgen-$WBV-$T.tar.gz" |
    tar -xz -C "$WB" --strip-components=1
fi
BIN="$WB/wasm-bindgen"; [ -x "$BIN.exe" ] && BIN="$BIN.exe"

"$BIN" --target no-modules --no-typescript --out-dir "$OUT" \
  "$SRC/src/wasm/target/wasm32-unknown-unknown/release/demoparser2.wasm"
echo "$COMMIT" > "$OUT/VERSION"
ls -l "$OUT"
