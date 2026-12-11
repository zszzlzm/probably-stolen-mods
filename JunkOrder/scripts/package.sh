#!/usr/bin/env bash
# 打发布包：构建 -> 生成图标/封面 -> 组装干净文件夹 -> 校验 -> 压 zip -> 生成 steamcmd 上传用 .vdf
#
# 包内 preview 是 640×360（游戏内模组列表用）；工坊封面是 mod/preview.png 1280×720，
# 由 vdf 的 previewfile 单独指过去，不计入 contentfolder 体积。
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
PKG_NAME="JunkOrder-v$VER"
OUT="$DIST/$PKG_NAME"

echo "== build ($MOD_ID v$VER) =="
DOTNET_CLI_UI_LANGUAGE=en dotnet build "$ROOT/JunkOrder.csproj" -c Release -o "$ROOT/build" -v:minimal | tail -4
[ -s "$ROOT/build/JunkOrderMod.dll" ] || { echo "ERROR: build produced no dll" >&2; exit 1; }

echo "== art =="
PY="$(bash "$ROOT/../tools/find-python.sh" "import PIL, numpy")" || exit 1
export PYTHONIOENCODING=utf-8
"$PY" "$ROOT/scripts/gen_icon.py" || { echo "ERROR: icon generation failed" >&2; exit 1; }
"$PY" "$ROOT/scripts/make_cover.py" || { echo "ERROR: cover generation failed" >&2; exit 1; }

echo "== assemble =="
rm -rf "$OUT"
mkdir -p "$OUT/Localization" "$OUT/Textures/Items"
cp "$ROOT/build/JunkOrderMod.dll" "$OUT/"
cp "$MANIFEST" "$OUT/"
cp "$ROOT/packaging/README.txt" "$OUT/"
# 包内用 640×360 缩略图，工坊封面另走 previewfile
cp "$ROOT/build/preview_640.png" "$OUT/preview.png"
cp "$ROOT/mod/Localization/"*.csv "$OUT/Localization/"
cp "$ROOT/mod/Textures/Items/"*.png "$OUT/Textures/Items/"

echo "== verify =="
fail() { echo "VERIFY FAILED: $*" >&2; exit 1; }

[ -s "$OUT/manifest.xml" ] || fail "manifest.xml missing"
[ -s "$OUT/JunkOrderMod.dll" ] || fail "dll missing"
[ -s "$OUT/README.txt" ] || fail "README.txt missing"
[ -s "$OUT/preview.png" ] || fail "preview.png missing"
[ -s "$OUT/Textures/Items/jo_scrap.png" ] || fail "Textures/Items/jo_scrap.png missing"

# 网络槽 72x72 + preserveAspect：36x36 才能整数 2x；48 会变成 1.5x 点采样。
read -r ICON_W ICON_H < <("$PY" -c 'import sys; from PIL import Image; print(*Image.open(sys.argv[1]).size)' "$OUT/Textures/Items/jo_scrap.png" | tr -d '\r')
[ "$ICON_W" = "36" ] && [ "$ICON_H" = "36" ] || fail "jo_scrap is ${ICON_W}x${ICON_H}, expected 36x36"
ICON_COLORS=$("$PY" -c 'import sys; from PIL import Image; im=Image.open(sys.argv[1]).convert("RGBA"); print(len({p for p in im.getdata() if p[3] > 0}))' "$OUT/Textures/Items/jo_scrap.png")
[ "$ICON_COLORS" -le 32 ] || fail "jo_scrap uses $ICON_COLORS colors; UI budget is 32"

read -r COVER_W COVER_H < <("$PY" -c 'import sys; from PIL import Image; print(*Image.open(sys.argv[1]).size)' "$ROOT/mod/preview.png" | tr -d '\r')
[ "$COVER_W" = "1280" ] && [ "$COVER_H" = "720" ] || fail "workshop cover is ${COVER_W}x${COVER_H}, expected 1280x720"
read -r SMALL_W SMALL_H < <("$PY" -c 'import sys; from PIL import Image; print(*Image.open(sys.argv[1]).size)' "$OUT/preview.png" | tr -d '\r')
[ "$SMALL_W" = "640" ] && [ "$SMALL_H" = "360" ] || fail "package preview is ${SMALL_W}x${SMALL_H}, expected 640x360"
COVER_SIZE=$(stat -c%s "$ROOT/mod/preview.png")
SMALL_SIZE=$(stat -c%s "$OUT/preview.png")
[ "$COVER_SIZE" -lt 1048576 ] || fail "workshop cover is larger than 1 MB ($COVER_SIZE bytes)"
[ "$SMALL_SIZE" -lt 400000 ] || fail "package preview is larger than 400 KB ($SMALL_SIZE bytes)"

grep -q "<Name>买垃圾" "$OUT/manifest.xml" || fail "manifest name is not 买垃圾"
grep -q "<ModVersion>$VER</ModVersion>" "$OUT/manifest.xml" || fail "manifest version mismatch"
grep -q "<Version>1.0.1.5</Version>" "$OUT/manifest.xml" || fail "manifest does not list 1.0.1.5"
grep -q "<Assembly>JunkOrderMod.dll</Assembly>" "$OUT/manifest.xml" || fail "manifest does not list the dll"
grep -q "<Capabilities" "$OUT/manifest.xml" || fail "manifest has no <Capabilities> element"

LOC_COUNT=$(ls "$OUT/Localization/"*.csv 2>/dev/null | wc -l)
[ "$LOC_COUNT" -ge 2 ] || fail "expected 2 localization files, found $LOC_COUNT"
grep -q '^order.title,"买垃圾"' "$OUT/Localization/zh.csv" || fail "zh order.title is not 买垃圾"
grep -q '^order.title,"Buy Junk"' "$OUT/Localization/en.csv" || fail "en order.title is not Buy Junk"
for f in "$OUT/Localization/"*.csv; do
	[ -s "$f" ] || fail "$(basename "$f") is empty"
	grep -q '^order.desc,' "$f" || fail "$(basename "$f") has no order.desc"
done

BAD=$(find "$OUT" -type f \( -iname '*.exe' -o -iname '*.bat' -o -iname '*.cmd' -o -iname '*.ps1' \
	-o -iname '*.js' -o -iname '*.vbs' -o -iname '*.lnk' -o -iname '*.zip' -o -iname '*.7z' \
	-o -iname '*.rar' -o -iname '*.psd' -o -iname '*.aseprite' -o -iname '*.pdb' \
	-o \( -iname '*.dll' ! -iname 'JunkOrderMod.dll' \) \) -print)
[ -z "$BAD" ] || fail "forbidden files in package: $BAD"

echo "  dll          $(stat -c%s "$OUT/JunkOrderMod.dll") bytes"
echo "  icon         ${ICON_W}x${ICON_H}, $ICON_COLORS colors"
echo "  cover        ${COVER_W}x${COVER_H}, $COVER_SIZE bytes"
echo "  preview      ${SMALL_W}x${SMALL_H}, $SMALL_SIZE bytes"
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
VDF="$DIST/${MOD_ID}.vdf"
WIN_OUT="$(cygpath -m "$OUT" 2>/dev/null || echo "$OUT")"
WIN_PREVIEW="$(cygpath -m "$ROOT/mod/preview.png" 2>/dev/null || echo "$ROOT/mod/preview.png")"
PUB_ID="0"
VIS="2"
if [ -f "$VDF" ]; then
	PREV_ID="$(grep -oE '"publishedfileid"[[:space:]]*"[0-9]+"' "$VDF" | grep -oE '[0-9]+' | head -1 || true)"
	[ -n "${PREV_ID:-}" ] && PUB_ID="$PREV_ID"
	PREV_VIS="$(grep -oE '"visibility"[[:space:]]*"[0-9]+"' "$VDF" | grep -oE '[0-9]+' | head -1 || true)"
	[ -n "${PREV_VIS:-}" ] && VIS="$PREV_VIS"
fi
VIS="${VIS_OVERRIDE:-$VIS}"
CHANGENOTE="${CHANGENOTE:-v$VER 更新。}"

DESC_FILE="$ROOT/packaging/workshop_description.txt"
[ -s "$DESC_FILE" ] || { echo "ERROR: $DESC_FILE missing" >&2; exit 1; }
DESC_ESC="$("$PY" -c '
import sys
t = open(sys.argv[1], encoding="utf-8").read().rstrip()
bad = [i + 1 for i, l in enumerate(t.split("\n")) if chr(34) in l]
if bad:
    sys.stderr.write("ERROR: ASCII double quote in %s at line(s) %s\n" % (sys.argv[1], ", ".join(map(str, bad))))
    raise SystemExit(1)
size = len(t.encode("utf-8"))
if size > 7900:
    sys.stderr.write("ERROR: %s is %d UTF-8 bytes; Steam rejects descriptions over 8000\n" % (sys.argv[1], size))
    raise SystemExit(1)
sys.stderr.write("  description  %d bytes\n" % size)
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
cp "$DESC_FILE" "$DIST/workshop_description.txt"
echo "  $VDF (publishedfileid=$PUB_ID visibility=$VIS)"
echo ""
echo "package ready:"
echo "  folder : $OUT"
echo "  zip    : $ZIP"
echo "  vdf    : $VDF"
