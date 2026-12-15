#!/bin/sh
# Build the game for one target into dist/<target>/.
# usage: scripts/build.sh macos|linux|win64
# macos needs SDL2 (brew install sdl2, or SDL2_PREFIX=/path/to/sdl2-install)
# linux  needs gcc + SDL2/X11 dev packages
# win64  needs mingw-w64 (x86_64-w64-mingw32-gcc) or runs on Windows with gcc on PATH
set -e
cd "$(dirname "$0")/.."
. ./game.config
TARGET=${1:?usage: build.sh macos|linux|win64}
OUT="dist/$TARGET/$OUT_NAME"
mkdir -p "$OUT"
case "$TARGET" in
  macos)
    python3 engine/switchrecomp.py "$EXTRACTED_DIR" -o "$OUT_NAME" --target macos --backend sdl2 --outdir "$OUT" --cc clang ;;
  linux)
    python3 engine/switchrecomp.py "$EXTRACTED_DIR" -o "$OUT_NAME" --target linux --backend x11 --outdir "$OUT" --cc "${CC:-gcc}" ;;
  win64)
    CC=${CC:-x86_64-w64-mingw32-gcc}
    command -v "$CC" >/dev/null || CC=gcc
    python3 engine/switchrecomp.py "$EXTRACTED_DIR" -o "$OUT_NAME" --target win64 --backend win32 --outdir "$OUT" --cc "$CC" ;;
  *) echo "unknown target $TARGET"; exit 1 ;;
esac
# Meat Boy controls: arrows also drive the left stick, LShift = ZR/RT (run/slide).
# The runtime rewrites the ini on first start but preserves loaded values, so seeding works.
INI="$OUT/$OUT_NAME.ini"
if [ -f "$INI" ]; then
  sed -i.bak -e 's/^arrows_stick=.*/arrows_stick=1/' -e 's/^keymap=.*/keymap=LShift:9/' -e 's/^forced_vsync=.*/forced_vsync=1/' "$INI" && rm -f "$INI.bak"
  grep -q '^arrows_stick=' "$INI" || echo 'arrows_stick=1' >> "$INI"
  grep -q '^keymap=' "$INI" || echo 'keymap=LShift:9' >> "$INI"
  grep -q '^forced_vsync=' "$INI" || echo 'forced_vsync=1' >> "$INI"   # Meat Boy timing is frame-based: locked 60 with vsync
  grep -q '^emu_mods=' "$INI" || echo 'emu_mods=1' >> "$INI"      # borrow RomFS mods from Ryujinx/Eden folders
  grep -q '^emu_saves=' "$INI" || echo 'emu_saves=1' >> "$INI"    # borrow the emulator account save until we have our own
fi
# mods + states folders travel with the game (empty is fine)
mkdir -p "$OUT/mods" "$OUT/states"
touch "$OUT/mods/.keep" "$OUT/states/.keep"
echo "built: $OUT"
