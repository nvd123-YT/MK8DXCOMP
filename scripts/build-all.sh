#!/bin/sh
# Maintainer release build: all three platforms + packages, from a local game/ dump.
# macOS builds natively; linux/win64 build where their toolchains are available
# (linux+mingw for win64 also works from a Linux box; on macOS install mingw-w64).
set -e
cd "$(dirname "$0")/.."
for t in macos linux win64; do
  echo "=== $t ==="
  sh scripts/build.sh $t
done
sh scripts/package-mac.sh
sh scripts/package-linux.sh
sh scripts/package-win.sh
echo "done: dist/*.zip dist/*.tar.gz dist/*.AppImage"
