#!/usr/bin/env bash
# 构建 + 部署垃圾订购模组。部署前请先关游戏：运行中 DLL 会被锁。
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
GAME="${JUNK_ORDER_GAME_DIR:-/f/SteamLibrary/steamapps/common/Probably Stolen}"
MODS="$GAME/Mods/JunkOrder"

echo "== build =="
DOTNET_CLI_UI_LANGUAGE=en dotnet build "$ROOT/JunkOrder.csproj" -c Release -o "$ROOT/build" -v:minimal | tail -4

echo "== deploy =="
mkdir -p "$MODS/Localization"
# 先复制唯一会被游戏锁住的 DLL：失败就整体放弃，不留「贴图/语言包换了、DLL 没换」的半套状态。
if ! cp "$ROOT/build/JunkOrderMod.dll" "$MODS/" 2>/dev/null; then
	echo "DEPLOY FAILED: JunkOrderMod.dll is locked (game still running?); nothing else was touched" >&2
	exit 1
fi
cp "$ROOT/mod/manifest.xml" "$MODS/"
cp "$ROOT/packaging/README.txt" "$MODS/"
rm -f "$MODS/Localization/"*.csv
cp "$ROOT/mod/Localization/"*.csv "$MODS/Localization/"
mkdir -p "$MODS/Textures/Items"
rm -f "$MODS/Textures/Items/"*.png
cp "$ROOT/mod/Textures/Items/"*.png "$MODS/Textures/Items/"
# 游戏内模组列表读的是 Mods/<folder>/preview.png；优先用 640×360 的小图，和发布包一致。
if [ -f "$ROOT/build/preview_640.png" ]; then
	cp "$ROOT/build/preview_640.png" "$MODS/preview.png"
elif [ -f "$ROOT/mod/preview.png" ]; then
	cp "$ROOT/mod/preview.png" "$MODS/preview.png"
fi

echo "== verify =="
[ -s "$MODS/JunkOrderMod.dll" ] || { echo "DEPLOY FAILED: dll missing" >&2; exit 1; }
[ -s "$MODS/manifest.xml" ] || { echo "DEPLOY FAILED: manifest missing" >&2; exit 1; }
[ -s "$MODS/Textures/Items/jo_scrap.png" ] || { echo "DEPLOY FAILED: card icon missing" >&2; exit 1; }
LOC_COUNT=0
for f in "$ROOT/mod/Localization/"*.csv; do
	base="$(basename "$f")"
	[ -s "$MODS/Localization/$base" ] || { echo "DEPLOY FAILED: $base missing in $MODS/Localization" >&2; exit 1; }
	LOC_COUNT=$((LOC_COUNT + 1))
done
[ "$LOC_COUNT" -ge 2 ] || { echo "DEPLOY FAILED: expected 2 localization files, found $LOC_COUNT" >&2; exit 1; }

echo "deployed -> $MODS"
echo "  dll: $(stat -c%s "$MODS/JunkOrderMod.dll") bytes"
echo "  localization: $LOC_COUNT file(s)"
