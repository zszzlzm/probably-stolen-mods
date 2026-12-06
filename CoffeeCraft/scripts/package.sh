#!/usr/bin/env bash
# 打 CoffeeCraft 的工坊发布包：
#   构建（发布版，不带探针） -> 出封面 -> 组装干净目录 -> 校验 -> 压 zip -> sha256 -> 写 vdf
#
# 用法：bash scripts/package.sh
#   带变更说明：CHANGENOTE="v1.0.1：修了 …" bash scripts/package.sh
#   首次上传想直接公开：VIS_OVERRIDE=0 bash scripts/package.sh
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
PKG_NAME="CoffeeCraft-v$VER"
OUT="$DIST/$PKG_NAME"

echo "== build ($MOD_ID v$VER) =="
# 发布版必须 -p:CoffeeProbe=false：验证机 cc_probe 不进 DLL（K-99）
DOTNET_CLI_UI_LANGUAGE=en dotnet build "$ROOT/CoffeeCraft.csproj" -c Release \
	-p:CoffeeProbe=false -o "$ROOT/build" -v:minimal | tail -4
[ -s "$ROOT/build/CoffeeCraftMod.dll" ] || { echo "ERROR: build produced no dll" >&2; exit 1; }

PY="$(bash "$ROOT/../tools/find-python.sh" "import PIL, numpy")" || exit 1
export PYTHONIOENCODING=utf-8

echo "== cover =="
"$PY" "$ROOT/scripts/make_cover.py" || { echo "ERROR: cover generation failed" >&2; exit 1; }

echo "== assemble =="
rm -rf "$OUT"
mkdir -p "$OUT/Localization" "$OUT/Books" "$OUT/Textures"
cp "$ROOT/build/CoffeeCraftMod.dll" "$OUT/"
cp "$MANIFEST" "$OUT/"
cp "$ROOT/mod/preview.png" "$OUT/"
cp "$ROOT/mod/Localization/"*.csv "$OUT/Localization/"
cp "$ROOT/mod/Books/"* "$OUT/Books/"
for d in Sounds Textures/Items Textures/Paper; do
	mkdir -p "$OUT/$d"
	cp "$ROOT/mod/$d/"* "$OUT/$d/"
done
cp "$ROOT/packaging/README.txt" "$OUT/"

echo "== verify =="
fail() { echo "VERIFY FAILED: $*" >&2; exit 1; }

[ -s "$OUT/manifest.xml" ] || fail "manifest.xml missing"
grep -q "<Assembly>CoffeeCraftMod.dll</Assembly>" "$OUT/manifest.xml" || fail "manifest does not list the dll"
grep -q "<Capabilities" "$OUT/manifest.xml" || fail "manifest has no <Capabilities> element"
grep -q "<ID>$MOD_ID</ID>" "$OUT/manifest.xml" || fail "manifest ID changed"

# 封面：工坊要求 1280x720，且 Steam 对预览图有体积上限
[ -s "$OUT/preview.png" ] || fail "preview.png missing"
"$PY" - "$OUT/preview.png" <<'PYEOF' || fail "preview.png failed the size check"
import sys
from PIL import Image
im = Image.open(sys.argv[1])
print("  preview      %s %s %d bytes" % (im.size, im.mode, __import__("os").path.getsize(sys.argv[1])))
if im.size != (1280, 720):
    sys.exit("expected 1280x720, got %s" % (im.size,))
if __import__("os").path.getsize(sys.argv[1]) > 1048576:
    sys.exit("preview larger than 1 MB")
PYEOF

# DLL：必须带本模组 id 和手册 id。
# 注意不能拿 cc_probe 判「探针有没有被排掉」：-p:CoffeeProbe=false 关掉的是**注册那几行**，
# ProbeMachine 这个类的字符串常量照样会编进程序集（C# 不做类型裁剪）。要断言它没被注册，
# 只能进游戏看商店里有没有「技术验证机」，不在打包阶段判。
"$PY" - "$OUT/CoffeeCraftMod.dll" <<'PYEOF' || fail "dll content check failed"
import sys
blob = open(sys.argv[1], "rb").read()
def has(s):
    return s.encode("utf-16-le") in blob
for needle in ("harness.coffee-craft", "cc_manual", "cc_brewer"):
    print("  dll          %-22s %s" % (needle, "present" if has(needle) else "absent"))
    if not has(needle):
        sys.exit("%s missing from dll" % needle)
PYEOF

# 语言包：两份、键数一致、不少于 200 条
LOC_COUNT=$(ls "$OUT/Localization/"*.csv 2>/dev/null | wc -l)
[ "$LOC_COUNT" -eq 2 ] || fail "expected exactly 2 localization files, found $LOC_COUNT"
"$PY" - "$OUT/Localization" <<'PYEOF' || fail "localization key counts differ or too few"
import csv, sys, pathlib
d = pathlib.Path(sys.argv[1])
counts = {}
for p in sorted(d.glob("*.csv")):
    with p.open(encoding="utf-8", newline="") as f:
        # CSV 头两行是注释（以 # 开头），不是文案键
        counts[p.name] = sum(1 for row in csv.reader(f)
                              if row and row[0].strip() and not row[0].lstrip().startswith("#"))
print("  localization %s" % ", ".join("%s=%d" % kv for kv in counts.items()))
if len(set(counts.values())) != 1:
    sys.exit("key counts differ between locales")
if min(counts.values()) < 200:
    sys.exit("too few keys")
PYEOF

# 物品贴图：尺寸必须和代码里的占位一致
"$PY" - "$OUT/Textures/Items" <<'PYEOF' || fail "item texture size mismatch"
import sys, pathlib
from PIL import Image
EXPECT = {
    "cc_roaster.png": (48, 64), "cc_grinder.png": (32, 48), "cc_brewer.png": (48, 64),
    "cc_coffee.png": (16, 32), "cc_book.png": (32, 48), "cc_bean_green.png": (16, 16),
    "cc_icon_barista.png": (19, 19),
    "cc_coffee_light.png": (16, 32), "cc_coffee_medium.png": (16, 32),
    "cc_coffee_dark.png": (16, 32), "cc_coffee_burnt.png": (16, 32),
}
d = pathlib.Path(sys.argv[1])
names = {p.name for p in d.glob("*.png")}
missing = set(EXPECT) - names
if missing:
    sys.exit("missing item textures: %s" % sorted(missing))
for name, size in EXPECT.items():
    im = Image.open(d / name)
    if im.size != size or im.mode != "RGBA":
        sys.exit("%s is %s %s, expected %s RGBA" % (name, im.size, im.mode, size))
print("  textures     %d item + %d paper png" % (len(names), len(list((d.parent / "Paper").glob("*.png")))))
PYEOF

# 手册与音效
[ -s "$OUT/Books/cc_manual.json" ] || fail "Books/cc_manual.json missing"
"$PY" - "$OUT/Books/cc_manual.json" <<'PYEOF' || fail "manual json is not valid"
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
pages = d.get("pages") if isinstance(d, dict) else None
print("  manual       %s pages" % (len(pages) if isinstance(pages, list) else "?"))
if not isinstance(pages, list) or len(pages) < 9:
    sys.exit("expected at least 9 manual pages")
PYEOF

WAV_COUNT=$(ls "$OUT/Sounds/"*.wav 2>/dev/null | wc -l)
[ "$WAV_COUNT" -ge 15 ] || fail "expected at least 15 sounds, found $WAV_COUNT"
for f in "$OUT/Sounds/"*.wav; do
	head -c 4 "$f" | grep -q "RIFF" || fail "$(basename "$f") is not a RIFF wav"
done

# 模组扫描器会拒绝的载荷
BAD=$(find "$OUT" -type f \( -iname '*.exe' -o -iname '*.bat' -o -iname '*.cmd' -o -iname '*.ps1' \
	-o -iname '*.js' -o -iname '*.vbs' -o -iname '*.lnk' -o -iname '*.zip' -o -iname '*.7z' \
	-o -iname '*.rar' -o -iname '*.psd' -o -iname '*.aseprite' -o -iname '*.pdb' -o -iname '*.json.bak' \
	-o \( -iname '*.dll' ! -iname 'CoffeeCraftMod.dll' \) \) -print)
[ -z "$BAD" ] || fail "forbidden files in package: $BAD"

echo "  dll          $(stat -c%s "$OUT/CoffeeCraftMod.dll") bytes"
echo "  sounds       $WAV_COUNT wav"
echo "  files        $(find "$OUT" -type f | wc -l)"
echo "  size         $(du -sh "$OUT" | cut -f1)"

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
tail -1 "$DIST/SHA256SUMS.txt"

echo "== steamcmd vdf =="
VDF="$DIST/${MOD_ID}.vdf"
WIN_OUT="$(cygpath -m "$OUT" 2>/dev/null || echo "$OUT")"
WIN_PREVIEW="$(cygpath -m "$OUT/preview.png" 2>/dev/null || echo "$OUT/preview.png")"

# 已经上传过就沿用 SteamCMD 写回的 id 与可见性，否则会新建重复条目
PUB_ID="0"
VIS="2"
if [ -f "$VDF" ]; then
	PREV_ID="$(grep -oE '"publishedfileid"[[:space:]]*"[0-9]+"' "$VDF" | grep -oE '[0-9]+' | head -1 || true)"
	[ -n "${PREV_ID:-}" ] && PUB_ID="$PREV_ID"
	PREV_VIS="$(grep -oE '"visibility"[[:space:]]*"[0-9]+"' "$VDF" | grep -oE '[0-9]+' | head -1 || true)"
	[ -n "${PREV_VIS:-}" ] && VIS="$PREV_VIS"
fi
# dist/ 不进仓库：vdf 丢了（换机 / 清理）时从入库的 workshop_id.txt 恢复 id，
# 否则首次发布之后重新打包会再新建一个重复条目。
if [ "$PUB_ID" = "0" ] && [ -s "$ROOT/packaging/workshop_id.txt" ]; then
	PUB_ID="$(grep -oE '^[0-9]+$' "$ROOT/packaging/workshop_id.txt" | head -1)"
fi
VIS="${VIS_OVERRIDE:-$VIS}"
CHANGENOTE="${CHANGENOTE:-v$VER 首次发布。}"

# 工坊长描述写进 vdf，省掉每次手动粘贴。
# KeyValues 没有转义：值里出现 ASCII 双引号会提前截断字符串、整份 vdf 解析失败，所以直接拒收。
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

TITLE="$(grep -o '<Name>[^<]*' "$MANIFEST" | head -1 | sed 's/<Name>//')"
cat > "$VDF" <<EOF
"workshopitem"
{
	"appid"			"4348910"
	"publishedfileid"	"$PUB_ID"
	"contentfolder"		"$WIN_OUT"
	"previewfile"		"$WIN_PREVIEW"
	"visibility"		"$VIS"
	"title"			"$TITLE"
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
