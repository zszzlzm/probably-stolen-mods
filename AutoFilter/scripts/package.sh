#!/usr/bin/env bash
# 打自动滤水机的安装包：构建 -> 用 a 版拼装图替换物品贴图 -> 组装干净文件夹 -> 校验 -> 压 zip
#
# 工坊条目首发：vdf 的 publishedfileid 为 0；上传拿到回执 id 后写回 vdf，后续更新自动继承。
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MANIFEST="$ROOT/mod/manifest.xml"
DIST="$ROOT/dist"

VER="$(grep -o '<ModVersion>[^<]*' "$MANIFEST" | head -1 | sed 's/<ModVersion>//')"
MOD_ID="$(grep -o '<ID>[^<]*' "$MANIFEST" | head -1 | sed 's/<ID>//')"
NAME="$(grep -o '<Name>[^<]*' "$MANIFEST" | head -1 | sed 's/<Name>//')"
if [ -z "$VER" ] || [ -z "$MOD_ID" ] || [ -z "$NAME" ]; then
	echo "ERROR: cannot read ModVersion/ID/Name from $MANIFEST" >&2
	exit 1
fi
PKG_NAME="AutoFilter-v$VER"
OUT="$DIST/$PKG_NAME"

echo "== build ($MOD_ID v$VER) =="
DOTNET_CLI_UI_LANGUAGE=en dotnet build "$ROOT/AutoFilter.csproj" -c Release -o "$ROOT/build" -v:minimal | tail -4
[ -s "$ROOT/build/AutoFilterMod.dll" ] || { echo "ERROR: build produced no dll" >&2; exit 1; }

echo "== art =="
PY="$(bash "$ROOT/../tools/find-python.sh" "import PIL, numpy")" || exit 1
export PYTHONIOENCODING=utf-8
# a 版：两套独立框，左右罐在 x24 相接；这是玩家选定的版本。
# gen_icon.py 会调 compose_icon.py + make_card.py，并写回 mod/Textures/Items。
"$PY" "$ROOT/scripts/gen_icon.py" || { echo "ERROR: icon generation failed" >&2; exit 1; }

echo "== assemble =="
rm -rf "$OUT"
mkdir -p "$OUT/Localization" "$OUT/Textures/Items"
cp "$ROOT/build/AutoFilterMod.dll" "$OUT/"
cp "$MANIFEST" "$OUT/"
cp "$ROOT/packaging/README.txt" "$OUT/"
cp "$ROOT/mod/Localization/"*.csv "$OUT/Localization/"
cp "$ROOT/mod/Textures/Items/"*.png "$OUT/Textures/Items/"
cp "$ROOT/mod/preview.png" "$OUT/"

echo "== verify =="
fail() { echo "VERIFY FAILED: $*" >&2; exit 1; }

[ -s "$OUT/AutoFilterMod.dll" ] || fail "dll missing"
[ -s "$OUT/manifest.xml" ] || fail "manifest.xml missing"
[ -s "$OUT/README.txt" ] || fail "README.txt missing"
[ -s "$OUT/preview.png" ] || fail "preview.png missing"
PREVIEW_SIZE=$(stat -c%s "$OUT/preview.png")
[ "$PREVIEW_SIZE" -lt 1048576 ] || fail "preview.png is larger than 1 MB ($PREVIEW_SIZE bytes)"
[ -s "$OUT/Textures/Items/af_filter.png" ] || fail "Textures/Items/af_filter.png missing"
[ -s "$OUT/Textures/Items/af_card.png" ] || fail "Textures/Items/af_card.png missing"

read -r ICON_W ICON_H < <("$PY" -c 'import sys; from PIL import Image; print(*Image.open(sys.argv[1]).size)' "$OUT/Textures/Items/af_filter.png" | tr -d '\r')
[ "$ICON_W" = "48" ] && [ "$ICON_H" = "48" ] || fail "af_filter is ${ICON_W}x${ICON_H}, expected 48x48"
ICON_COLORS=$("$PY" -c 'import sys; from PIL import Image; im=Image.open(sys.argv[1]).convert("RGBA"); print(len({p for p in im.getdata() if p[3] > 0}))' "$OUT/Textures/Items/af_filter.png")
[ "$ICON_COLORS" -le 32 ] || fail "af_filter uses $ICON_COLORS colors; machine budget is 32"
ICON_HASH=$("$PY" -c 'import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$OUT/Textures/Items/af_filter.png")

read -r CARD_W CARD_H < <("$PY" -c 'import sys; from PIL import Image; print(*Image.open(sys.argv[1]).size)' "$OUT/Textures/Items/af_card.png" | tr -d '\r')
[ "$CARD_W" = "36" ] && [ "$CARD_H" = "36" ] || fail "af_card is ${CARD_W}x${CARD_H}, expected 36x36"
CARD_COLORS=$("$PY" -c 'import sys; from PIL import Image; im=Image.open(sys.argv[1]).convert("RGBA"); print(len({p for p in im.getdata() if p[3] > 0}))' "$OUT/Textures/Items/af_card.png")
[ "$CARD_COLORS" -le 32 ] || fail "af_card uses $CARD_COLORS colors; UI budget is 32"

grep -q "<ID>$MOD_ID</ID>" "$OUT/manifest.xml" || fail "manifest id mismatch"
grep -q "<ModVersion>$VER</ModVersion>" "$OUT/manifest.xml" || fail "manifest version mismatch"
grep -q "<Assembly>AutoFilterMod.dll</Assembly>" "$OUT/manifest.xml" || fail "manifest does not list the dll"
grep -q "<Capabilities" "$OUT/manifest.xml" || fail "manifest has no <Capabilities> element"

LOC_COUNT=$(ls "$OUT/Localization/"*.csv 2>/dev/null | wc -l)
[ "$LOC_COUNT" -ge 2 ] || fail "expected 2 localization files, found $LOC_COUNT"
for f in "$OUT/Localization/"*.csv; do
	[ -s "$f" ] || fail "$(basename "$f") is empty"
	grep -q '^af.name,' "$f" || fail "$(basename "$f") has no af.name"
	grep -q '^upgrade.title,' "$f" || fail "$(basename "$f") has no upgrade.title"
done

BAD=$(find "$OUT" -type f \( -iname '*.exe' -o -iname '*.bat' -o -iname '*.cmd' -o -iname '*.ps1' \
	-o -iname '*.js' -o -iname '*.vbs' -o -iname '*.lnk' -o -iname '*.zip' -o -iname '*.7z' \
	-o -iname '*.rar' -o -iname '*.psd' -o -iname '*.aseprite' -o -iname '*.pdb' \
	-o \( -iname '*.dll' ! -iname 'AutoFilterMod.dll' \) \) -print)
[ -z "$BAD" ] || fail "forbidden files in package: $BAD"

echo "  dll          $(stat -c%s "$OUT/AutoFilterMod.dll") bytes"
echo "  icon         ${ICON_W}x${ICON_H}, $ICON_COLORS colors, sha256 $ICON_HASH"
echo "  card         ${CARD_W}x${CARD_H}, $CARD_COLORS colors"
echo "  files        $(find "$OUT" -type f | wc -l)"

echo "== zip =="
ZIP="$DIST/$PKG_NAME.zip"
rm -f "$ZIP"
bash "$ROOT/../tools/make_zip.sh" "$ZIP" "$OUT"
[ -s "$ZIP" ] || fail "zip was not created"
echo "  $ZIP ($(stat -c%s "$ZIP") bytes)"

echo "== checksums =="
{
	echo "# $PKG_NAME"
	( cd "$OUT" && find . -type f | sed 's|^\./||' | sort | while read -r f; do
		printf '%s  %s\n' "$(sha256sum "$f" | cut -d' ' -f1)" "$f"
	done )
	echo ""
	printf '%s  %s\n' "$(sha256sum "$ZIP" | cut -d' ' -f1)" "$(basename "$ZIP")"
} > "$DIST/SHA256SUMS.txt"
cat "$DIST/SHA256SUMS.txt"

echo "== steamcmd vdf =="
VDF="$DIST/$MOD_ID.vdf"
WIN_OUT="$(cygpath -m "$OUT" 2>/dev/null || echo "$OUT")"
WIN_PREVIEW="$(cygpath -m "$ROOT/mod/preview.png" 2>/dev/null || echo "$ROOT/mod/preview.png")"
PUB_ID="0"
VIS="0"
if [ -f "$VDF" ]; then
	PREV_ID="$(grep -oE '"publishedfileid"[[:space:]]*"[0-9]+"' "$VDF" | grep -oE '[0-9]+' | head -1 || true)"
	[ -n "${PREV_ID:-}" ] && PUB_ID="$PREV_ID"
	PREV_VIS="$(grep -oE '"visibility"[[:space:]]*"[0-9]+"' "$VDF" | grep -oE '[0-9]+' | head -1 || true)"
	[ -n "${PREV_VIS:-}" ] && VIS="$PREV_VIS"
fi
VIS="${VIS_OVERRIDE:-$VIS}"
if [ "$PUB_ID" = "0" ]; then
	CHANGENOTE="${CHANGENOTE:-v$VER 首次发布。}"
else
	CHANGENOTE="${CHANGENOTE:-v$VER 更新。}"
fi

# 工坊长描述直接写进 vdf。
# 坑：Steam 的 KeyValues **没有转义**，值里出现 ASCII 双引号会提前截断字符串、
# 整个 vdf 解析失败（"Bad expression token"）。所以源文件里禁止 ASCII 引号，用中文引号。
DESC_FILE="$ROOT/packaging/workshop_description.txt"
[ -s "$DESC_FILE" ] || { echo "ERROR: $DESC_FILE missing" >&2; exit 1; }
DESC_ESC="$("$PY" -c '
import sys
t = open(sys.argv[1], encoding="utf-8").read().rstrip()
bad = [i + 1 for i, l in enumerate(t.split("\n")) if chr(34) in l]
if bad:
    sys.stderr.write("ERROR: ASCII double quote in %s at line(s) %s; "
                     "KeyValues cannot escape it, use \u201c \u201d instead\n"
                     % (sys.argv[1], ", ".join(map(str, bad))))
    raise SystemExit(1)
sys.stdout.write(t)
' "$DESC_FILE")" || exit 1

cat > "$VDF" <<EOF
"workshopitem"
{
	"appid"			"4348910"
	"publishedfileid"	"$PUB_ID"
	"contentfolder"		"$WIN_OUT"
	"previewfile"		"$WIN_PREVIEW"
	"visibility"		"$VIS"
	"title"			"$NAME"
	"description"		"$DESC_ESC"
	"changenote"		"$CHANGENOTE"
}
EOF
cp "$ROOT/packaging/workshop_description.txt" "$DIST/workshop_description.txt"
echo "  $VDF (publishedfileid=$PUB_ID visibility=$VIS)"

echo ""
echo "package ready:"
echo "  folder : $OUT"
echo "  zip    : $ZIP"
echo "  vdf    : $VDF"
