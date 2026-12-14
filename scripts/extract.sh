#!/bin/sh
# Extract a Switch NSP (your own dump) into game/ (exefs/ + romfs/ + control/).
# usage: scripts/extract.sh <game.nsp> <prod.keys> [title.keys]
# needs: hactool (built into tools/hactool if missing), openssl, python3. no sudo.
set -e
cd "$(dirname "$0")/.."
NSP=${1:?usage: extract.sh <game.nsp> <prod.keys> [title.keys]}
KEYS=${2:?usage: extract.sh <game.nsp> <prod.keys> [title.keys]}
TITLEKEYS=${3:-}
. ./game.config
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

# hactool from source (pinned, no download of keys/games ever)
HACTOOL=tools/hactool
if [ ! -x "$HACTOOL" ]; then
  echo "building hactool..."
  mkdir -p tools
  rm -rf "$WORK/hactool"
  git clone -q --depth 1 https://github.com/SciresM/hactool.git "$WORK/hactool"
  cp "$WORK/hactool/config.mk.template" "$WORK/hactool/config.mk"
  (cd "$WORK/hactool" && make -j4 >/dev/null 2>&1 && cp hactool "$OLDPWD/tools/hactool")
fi

# newer prod.keys dumps (17-byte sources, 32-byte header keys) confuse old hactool:
# keep only the 16/32-byte entries it understands
python3 - "$KEYS" "$WORK/prod.keys" <<'EOF'
import sys
out = []
for ln in open(sys.argv[1]):
    ln = ln.strip()
    if "=" not in ln: continue
    k, v = [x.strip() for x in ln.split("=", 1)]
    if len(v) in (32, 64): out.append("%s = %s" % (k, v))
open(sys.argv[2], "w").write("\n".join(out) + "\n")
EOF

echo "unpacking NSP..."
"$HACTOOL" -t pfs0 -k "$WORK/prod.keys" -x --pfs0dir="$WORK" "$NSP" >/dev/null 2>&1
# find the program NCA (largest) and the control NCA (content type via hactool info)
PROG=$(ls -S "$WORK"/*.nca | head -1)
CTRL=""
for f in "$WORK"/*.nca; do
  if "$HACTOOL" -k "$WORK/prod.keys" -i "$f" 2>/dev/null | grep -q "Content Type:.*Control"; then CTRL=$f; fi
done

CK=$(python3 scripts/ticket_contentkey.py "$NSP" "$KEYS" $TITLEKEYS | head -1)
echo "content key: $CK"
rm -rf game && mkdir -p game
ok=""
for cand in $(python3 scripts/ticket_contentkey.py "$NSP" "$KEYS" $TITLEKEYS); do
  rm -rf game/exefs game/romfs
  "$HACTOOL" -k "$WORK/prod.keys" --contentkey=$cand --exefsdir=game/exefs --romfsdir=game/romfs "$PROG" >/dev/null 2>&1 || true
  if [ -f game/exefs/main ]; then ok=1; CK=$cand; break; fi
done
[ -n "$ok" ] || { echo "extraction failed for every candidate key (wrong prod.keys/title.keys?)"; exit 1; }
if [ -n "$CTRL" ]; then
  mkdir -p game/control
  "$HACTOOL" -k "$WORK/prod.keys" --romfsdir=game/control "$CTRL" >/dev/null 2>&1 || true
fi
echo "done: game/exefs ($(du -sh game/exefs | cut -f1)), game/romfs ($(du -sh game/romfs | cut -f1))"
