#!/usr/bin/env bash
# 打发布包：构建 -> 重新生成贴图与封面 -> 组装干净文件夹 -> 校验 -> 压 zip -> 生成 steamcmd 上传用 .vdf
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
PKG_NAME="HydroreedMineralFilter-v$VER"
OUT="$DIST/$PKG_NAME"

echo "== build ($MOD_ID v$VER) =="
DOTNET_CLI_UI_LANGUAGE=en dotnet build "$ROOT/HydroreedMineralFilter.csproj" -c Release -o "$ROOT/build" -v:minimal | tail -4
[ -s "$ROOT/build/HydroreedMineralFilterMod.dll" ] || { echo "ERROR: build produced no dll" >&2; exit 1; }

echo "== art =="
# 贴图和封面都是脚本生成的，打包时重跑一遍，保证 mod/ 里的定稿和脚本一致。
PY="$(bash "$ROOT/../tools/find-python.sh" "import PIL")" || exit 1
export PYTHONIOENCODING=utf-8
"$PY" "$ROOT/scripts/gen_icon.py" || { echo "ERROR: icon generation failed" >&2; exit 1; }
"$PY" "$ROOT/scripts/make_cover.py" || { echo "ERROR: cover generation failed" >&2; exit 1; }

echo "== assemble =="
rm -rf "$OUT"
mkdir -p "$OUT/Localization" "$OUT/Textures/Items"
cp "$ROOT/build/HydroreedMineralFilterMod.dll" "$OUT/"
cp "$MANIFEST" "$OUT/"
cp "$ROOT/packaging/README.txt" "$OUT/"
# 包内只放 640x360 缩略图；工坊封面仍用 mod/preview.png 的 1280x720 原图。
cp "$ROOT/build/preview_640.png" "$OUT/preview.png"
cp "$ROOT/mod/Localization/"*.csv "$OUT/Localization/"
cp "$ROOT/mod/Textures/Items/"*.png "$OUT/Textures/Items/"

echo "== verify =="
fail() { echo "VERIFY FAILED: $*" >&2; exit 1; }

[ -s "$OUT/manifest.xml" ] || fail "manifest.xml missing"
[ -s "$OUT/HydroreedMineralFilterMod.dll" ] || fail "dll missing"
[ -s "$OUT/README.txt" ] || fail "README.txt missing"
[ -s "$OUT/preview.png" ] || fail "preview.png missing"
[ -s "$OUT/Textures/Items/hmf_module.png" ] || fail "Textures/Items/hmf_module.png missing"
[ -s "$OUT/Textures/Items/hmf_card.png" ] || fail "Textures/Items/hmf_card.png missing"
read -r CARD_W CARD_H < <("$PY" -c 'import sys; from PIL import Image; print(*Image.open(sys.argv[1]).size)' "$OUT/Textures/Items/hmf_card.png" | tr -d '\r')
[ "$CARD_W" = "36" ] && [ "$CARD_H" = "36" ] || fail "hmf_card is ${CARD_W}x${CARD_H}, expected 36x36"
CARD_COLORS=$("$PY" -c 'import sys; from PIL import Image; im=Image.open(sys.argv[1]).convert("RGBA"); print(len({p for p in im.getdata() if p[3] > 0}))' "$OUT/Textures/Items/hmf_card.png")
[ "$CARD_COLORS" -ge 12 ] && [ "$CARD_COLORS" -le 14 ] || fail "hmf_card uses $CARD_COLORS colors; module budget is 12-14"
PREVIEW_SIZE=$(stat -c%s "$OUT/preview.png")
[ "$PREVIEW_SIZE" -lt 1048576 ] || fail "preview.png is larger than 1 MB ($PREVIEW_SIZE bytes)"
"$PY" - "$ROOT/mod/preview.png" "$OUT/preview.png" <<'PYEOF' || fail "preview dimensions are wrong (workshop 1280x720, package 640x360)"
import sys
from PIL import Image
w = Image.open(sys.argv[1]).size
p = Image.open(sys.argv[2]).size
if w != (1280, 720) or p != (640, 360):
    raise SystemExit(1)
PYEOF

grep -q "<Assembly>HydroreedMineralFilterMod.dll</Assembly>" "$OUT/manifest.xml" || fail "manifest does not list the dll"
grep -q "<Capabilities" "$OUT/manifest.xml" || fail "manifest has no <Capabilities> element"

LOC_COUNT=$(ls "$OUT/Localization/"*.csv 2>/dev/null | wc -l)
[ "$LOC_COUNT" -ge 2 ] || fail "expected 2 localization files, found $LOC_COUNT"
for f in "$OUT/Localization/"*.csv; do
	[ -s "$f" ] || fail "$(basename "$f") is empty"
	grep -q '^module.name,' "$f" || fail "$(basename "$f") has no module.name"
	grep -q '^upgrade.title,' "$f" || fail "$(basename "$f") has no upgrade.title"
	grep -q '^upgrade.pack.title,' "$f" || fail "$(basename "$f") has no upgrade.pack.title"
done

BAD=$(find "$OUT" -type f \( -iname '*.exe' -o -iname '*.bat' -o -iname '*.cmd' -o -iname '*.ps1' \
	-o -iname '*.js' -o -iname '*.vbs' -o -iname '*.lnk' -o -iname '*.zip' -o -iname '*.7z' \
	-o -iname '*.rar' -o -iname '*.psd' -o -iname '*.aseprite' -o -iname '*.pdb' \
	-o \( -iname '*.dll' ! -iname 'HydroreedMineralFilterMod.dll' \) \) -print)
[ -z "$BAD" ] || fail "forbidden files in package: $BAD"

echo "  dll          $(stat -c%s "$OUT/HydroreedMineralFilterMod.dll") bytes"
echo "  card         ${CARD_W}x${CARD_H}, $CARD_COLORS colors"
echo "  preview.png  $PREVIEW_SIZE bytes"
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

# 工坊长描述直接写进 vdf。KeyValues 没有转义：值里出现 ASCII 双引号会整份解析失败，
# 所以源文件只许用中文引号；顺带按字节查 8000 上限（超了 SteamCMD 只在最后一步报错）。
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
