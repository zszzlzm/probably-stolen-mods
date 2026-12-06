#!/usr/bin/env bash
# 打发布包：构建 -> 出封面 -> 组装干净文件夹 -> 校验 -> zip -> 生成 steamcmd 上传用 .vdf
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MANIFEST="$ROOT/mod/manifest.xml"
DIST="$ROOT/dist"

VER="$(grep -o '<ModVersion>[^<]*' "$MANIFEST" | head -1 | sed 's/<ModVersion>//')"
MOD_ID="$(grep -o '<ID>[^<]*' "$MANIFEST" | head -1 | sed 's/<ID>//')"
if [ -z "$VER" ] || [ -z "$MOD_ID" ]; then
	echo "ERROR: cannot read ModVersion/ID from $MANIFEST" >&2
	exit 1
fi
PKG_NAME="HeatNights-v$VER"
OUT="$DIST/$PKG_NAME"

echo "== build ($MOD_ID v$VER) =="
DOTNET_CLI_UI_LANGUAGE=en dotnet build "$ROOT/HeatNights.csproj" -c Release -o "$ROOT/build" -v:minimal | tail -4
[ -s "$ROOT/build/HeatNightsMod.dll" ] || { echo "ERROR: build produced no dll" >&2; exit 1; }

PY="$(bash "$ROOT/../tools/find-python.sh" "import PIL")" || exit 1
export PYTHONIOENCODING=utf-8

echo "== cover =="
"$PY" "$ROOT/scripts/make_cover.py" || { echo "ERROR: cover generation failed" >&2; exit 1; }

echo "== assemble =="
rm -rf "$OUT"
mkdir -p "$OUT/Localization"
cp "$ROOT/build/HeatNightsMod.dll" "$OUT/"
cp "$MANIFEST" "$OUT/"
cp "$ROOT/packaging/README.txt" "$OUT/"
cp "$ROOT/mod/preview.png" "$OUT/"
cp "$ROOT/mod/Localization/"*.csv "$OUT/Localization/"

echo "== verify =="
fail() { echo "VERIFY FAILED: $*" >&2; exit 1; }

[ -s "$OUT/manifest.xml" ] || fail "manifest.xml missing"
[ -s "$OUT/HeatNightsMod.dll" ] || fail "dll missing"
[ -s "$OUT/README.txt" ] || fail "README.txt missing"
[ -s "$OUT/preview.png" ] || fail "preview.png missing"
[ -s "$OUT/Localization/zh.csv" ] || fail "Localization/zh.csv missing"
[ -s "$OUT/Localization/en.csv" ] || fail "Localization/en.csv missing"
grep -q 'heat.tooltip.many' "$OUT/Localization/zh.csv" || fail "zh.csv lacks heat.tooltip.many"
grep -q 'heat.tooltip.one' "$OUT/Localization/zh.csv" || fail "zh.csv lacks heat.tooltip.one"
grep -q 'heat.tooltip.many' "$OUT/Localization/en.csv" || fail "en.csv lacks heat.tooltip.many"
grep -q 'heat.tooltip.one' "$OUT/Localization/en.csv" || fail "en.csv lacks heat.tooltip.one"

PREVIEW_SIZE=$(stat -c%s "$OUT/preview.png")
[ "$PREVIEW_SIZE" -lt 1048576 ] || fail "preview.png is larger than 1 MB ($PREVIEW_SIZE bytes)"
"$PY" - "$OUT/preview.png" <<'PYEOF' || fail "preview.png is not a 1280x720 image"
import sys
from PIL import Image
im = Image.open(sys.argv[1])
if im.size != (1280, 720):
    sys.exit(1)
PYEOF

grep -q "<Assembly>HeatNightsMod.dll</Assembly>" "$OUT/manifest.xml" || fail "manifest does not list the dll"
grep -q "<Capabilities" "$OUT/manifest.xml" || fail "manifest has no <Capabilities> element"
grep -q "<ID>$MOD_ID</ID>" "$OUT/manifest.xml" || fail "manifest ID changed"

BAD=$(find "$OUT" -type f \( -iname '*.exe' -o -iname '*.bat' -o -iname '*.cmd' -o -iname '*.ps1' \
	-o -iname '*.js' -o -iname '*.vbs' -o -iname '*.lnk' -o -iname '*.zip' -o -iname '*.7z' \
	-o -iname '*.rar' -o -iname '*.psd' -o -iname '*.aseprite' -o -iname '*.pdb' \
	-o \( -iname '*.dll' ! -iname 'HeatNightsMod.dll' \) \) -print)
[ -z "$BAD" ] || fail "forbidden files in package: $BAD"

echo "  dll          $(stat -c%s "$OUT/HeatNightsMod.dll") bytes"
echo "  preview.png  $PREVIEW_SIZE bytes"
echo "  loc          $(stat -c%s "$OUT/Localization/zh.csv") + $(stat -c%s "$OUT/Localization/en.csv") bytes"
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
WIN_PREVIEW="$(cygpath -m "$OUT/preview.png" 2>/dev/null || echo "$OUT/preview.png")"
PUB_ID="0"
VIS="2"
if [ -f "$VDF" ]; then
	PREV_ID="$(grep -oE '"publishedfileid"[[:space:]]*"[0-9]+"' "$VDF" | grep -oE '[0-9]+' | head -1 || true)"
	[ -n "${PREV_ID:-}" ] && PUB_ID="$PREV_ID"
	PREV_VIS="$(grep -oE '"visibility"[[:space:]]*"[0-9]+"' "$VDF" | grep -oE '[0-9]+' | head -1 || true)"
	[ -n "${PREV_VIS:-}" ] && VIS="$PREV_VIS"
fi
VIS="${VIS_OVERRIDE:-$VIS}"
# dist/ 不进仓库：vdf 丢了（换机 / 清理）时从入库的 workshop_id.txt 恢复 id，
# 否则首次发布之后重新打包会再新建一个重复条目。
if [ "$PUB_ID" = "0" ] && [ -s "$ROOT/packaging/workshop_id.txt" ]; then
	PUB_ID="$(grep -oE '^[0-9]+$' "$ROOT/packaging/workshop_id.txt" | head -1)"
fi
CHANGENOTE="${CHANGENOTE:-v$VER 更新。}"

TITLE="$(grep -o '<Name>[^<]*' "$MANIFEST" | head -1 | sed 's/<Name>//')"

# 工坊长描述整段写进 vdf。KeyValues 没有转义：值里出现 ASCII 双引号会提前截断、
# 整份 vdf 解析失败，所以命中就报错退出（CoffeeCraft 同一个做法）。
DESC_FILE="$ROOT/packaging/workshop_description.txt"
[ -s "$DESC_FILE" ] || { echo "ERROR: $DESC_FILE missing" >&2; exit 1; }
DESC_ESC="$("$PY" -c '
import sys
t = open(sys.argv[1], encoding="utf-8").read().rstrip()
bad = [i + 1 for i, l in enumerate(t.split("\n")) if chr(34) in l]
if bad:
    sys.stderr.write("ERROR: ASCII double quote in %s at line(s) %s; use \u201c \u201d instead\n"
                     % (sys.argv[1], ", ".join(map(str, bad))))
    raise SystemExit(1)
size = len(t.encode("utf-8"))
if size > 7900:
    sys.stderr.write("ERROR: %s is %d UTF-8 bytes; Steam rejects over 8000\n" % (sys.argv[1], size))
    raise SystemExit(1)
sys.stderr.write("  description  %d bytes\n" % size)
sys.stdout.write(t)
' "$DESC_FILE")" || exit 1

cat > "$VDF" <<EOF
"workshopitem"
{
	"appid"			"4348910"
	"publishedfileid"	"$PUB_ID"
	"contentfolder"		"$(cygpath -m "$OUT" 2>/dev/null || echo "$OUT")"
	"previewfile"		"$WIN_PREVIEW"
	"visibility"		"$VIS"
	"title"			"$TITLE"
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
