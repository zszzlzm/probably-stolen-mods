#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
GAME="${AUTO_FILTER_GAME_DIR:-/f/SteamLibrary/steamapps/common/Probably Stolen}"
MODS="$GAME/Mods/AutoFilter"

echo "== build =="
DOTNET_CLI_UI_LANGUAGE=en dotnet build "$ROOT/AutoFilter.csproj" -c Release -o "$ROOT/build" -v:minimal | tail -4

echo "== deploy =="
mkdir -p "$MODS/Localization" "$MODS/Textures/Items"
# 先复制唯一会被游戏锁住的 DLL：失败就整体放弃，不要先删语言包。
if ! cp "$ROOT/build/AutoFilterMod.dll" "$MODS/" 2>/dev/null; then
	echo "DEPLOY FAILED: AutoFilterMod.dll is locked (game still running?); nothing else was touched" >&2
	exit 1
fi
cp "$ROOT/mod/manifest.xml" "$MODS/"
rm -f "$MODS/Localization/"*.csv
cp "$ROOT/mod/Localization/"*.csv "$MODS/Localization/"
rm -f "$MODS/Textures/Items/"*.png
cp "$ROOT/mod/Textures/Items/"*.png "$MODS/Textures/Items/"
if [ -f "$ROOT/mod/preview.png" ]; then
	cp "$ROOT/mod/preview.png" "$MODS/"
fi

# 部署后自检：语言包缺失时直接失败，避免出现「整屏英文 + 原始 key」。
for f in zh.csv en.csv; do
	if [ ! -f "$MODS/Localization/$f" ]; then
		echo "DEPLOY FAILED: $MODS/Localization/$f missing" >&2
		exit 1
	fi
done

echo "== deployed =="
ls -la "$MODS"
