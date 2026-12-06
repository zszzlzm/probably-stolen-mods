#!/usr/bin/env bash
# 编译 + 部署到本地游戏：build/HeatNightsMod.dll -> Mods/HeatNights/
# 先关游戏（DLL 被占用时复制会失败，且此时不会动别的文件）。
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
GAME="${HEAT_NIGHTS_GAME_DIR:-/f/SteamLibrary/steamapps/common/Probably Stolen}"
MODS="$GAME/Mods/HeatNights"

echo "== build =="
DOTNET_CLI_UI_LANGUAGE=en dotnet build "$ROOT/HeatNights.csproj" -c Release -o "$ROOT/build" -v:minimal | tail -4

echo "== deploy =="
mkdir -p "$MODS/Localization"
if ! cp "$ROOT/build/HeatNightsMod.dll" "$MODS/" 2>/dev/null; then
	echo "DEPLOY FAILED: HeatNightsMod.dll is locked (game still running?); nothing else was touched" >&2
	exit 1
fi
cp "$ROOT/mod/manifest.xml" "$MODS/"
cp "$ROOT/mod/Localization/"*.csv "$MODS/Localization/"
if [ -f "$ROOT/mod/preview.png" ]; then
	cp "$ROOT/mod/preview.png" "$MODS/"
fi

echo "deployed -> $MODS"
echo "  dll: $(stat -c%s "$MODS/HeatNightsMod.dll") bytes"
echo "改完 DLL 后进游戏若提示未审核，先关游戏再跑："
echo "  python \"$(cd "$ROOT/.." && pwd)/tools/trust_local.py\" --folder \"$MODS\" --id harness.heat-nights --dll HeatNightsMod.dll"
