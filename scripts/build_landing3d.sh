#!/bin/sh
# Builds static/js/landing3d.min.js from frontend/src/landing3d.js.
#
# Only the parts of three.js the scene imports are bundled and minified, so the
# page ships a fraction of the library. Versions are pinned; the tools are
# installed in a temporary folder, never in the project.
set -eu

THREE_VERSION=0.187.0
ESBUILD_VERSION=0.28.2

ROOT=$(cd "$(dirname "$0")/.." && pwd)
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

cd "$WORK"
npm init -y >/dev/null
npm install --no-audit --no-fund --save-exact "three@$THREE_VERSION" "esbuild@$ESBUILD_VERSION" >/dev/null
cp "$ROOT/frontend/src/landing3d.js" "$WORK/entry.js"
./node_modules/.bin/esbuild entry.js --bundle --minify --format=esm --target=es2020 \
  --legal-comments=eof --outfile="$ROOT/static/js/landing3d.min.js"
echo "built static/js/landing3d.min.js ($(wc -c < "$ROOT/static/js/landing3d.min.js") bytes)"
