#!/bin/sh
# Layer an update (or DLC) NSP's exefs+romfs over the extracted base game in game/.
# usage: scripts/layer-update.sh <update-or-dlc.nsp> <prod.keys> [title.keys]
# order matters: base first (scripts/extract.sh), then update, then DLC.
# the update's exefs must win: newer game code (and, for MK8D, an SDK build whose
# NSOs carry the .eh_frame headers the recompiler's analyzer needs).
set -e
cd "$(dirname "$0")/.."
NSP=${1:?usage: layer-update.sh <update-or-dlc.nsp> <prod.keys> [title.keys]}
KEYS=${2:?usage: layer-update.sh <update-or-dlc.nsp> <prod.keys> [title.keys]}
TITLEKEYS=${3:-}
. ./game.config
HACTOOL=tools/hactool
[ -x "$HACTOOL" ] || { echo "tools/hactool missing: run scripts/extract.sh once first (it builds hactool)"; exit 1; }
[ -d "$EXTRACTED_DIR/exefs" ] || { echo "$EXTRACTED_DIR/exefs missing: run scripts/extract.sh <base.nsp> <prod.keys> first"; exit 1; }
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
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
"$HACTOOL" -t pfs0 -k "$WORK/prod.keys" -x --pfs0dir="$WORK" "$NSP" >/dev/null 2>&1
PROG=$(ls -S "$WORK"/*.nca 2>/dev/null | head -1)
[ -n "$PROG" ] || { echo "no NCA found in $NSP"; exit 1; }
for CK in $(python3 scripts/ticket_contentkey.py "$NSP" "$KEYS" $TITLEKEYS); do
  "$HACTOOL" -k "$WORK/prod.keys" --contentkey=$CK --exefsdir="$EXTRACTED_DIR/exefs" --romfsdir="$EXTRACTED_DIR/romfs" "$PROG" >/dev/null 2>&1 || true
  if [ -f "$EXTRACTED_DIR/exefs/main" ]; then echo "layered $(basename "$NSP") (content key $CK)"; exit 0; fi
done
echo "layering failed for $NSP (wrong prod.keys/title.keys?)"; exit 1
