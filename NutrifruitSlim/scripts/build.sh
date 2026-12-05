#!/usr/bin/env bash
# 编译 + 部署到本地游戏：build/NutrifruitSlimMod.dll -> Mods/NutrifruitSlim/
# 先关游戏（DLL 被占用时复制会失败，且此时不会动别的文件）。
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
GAME="${NUTRIFRUIT_SLIM_GAME_DIR:-/f/SteamLibrary/steamapps/common/Probably Stolen}"
MODS="$GAME/Mods/NutrifruitSlim"

echo "== build =="
DOTNET_CLI_UI_LANGUAGE=en dotnet build "$ROOT/NutrifruitSlim.csproj" -c Release -o "$ROOT/build" -v:minimal | tail -4

echo "== deploy =="
mkdir -p "$MODS/Textures/Items"
if ! cp "$ROOT/build/NutrifruitSlimMod.dll" "$MODS/" 2>/dev/null; then
	echo "DEPLOY FAILED: NutrifruitSlimMod.dll is locked (game still running?); nothing else was touched" >&2
	exit 1
fi
cp "$ROOT/mod/manifest.xml" "$MODS/"
cp "$ROOT/mod/Textures/Items/"*.png "$MODS/Textures/Items/"
if [ -f "$ROOT/mod/preview.png" ]; then
	cp "$ROOT/mod/preview.png" "$MODS/"
fi

echo "deployed -> $MODS"
echo "  dll: $(stat -c%s "$MODS/NutrifruitSlimMod.dll") bytes"
echo "  sprite: $(stat -c%s "$MODS/Textures/Items/nf_huge.png") bytes"
echo "改完 DLL 后进游戏若提示未审核，先关游戏再跑："
echo "  python \"$(cd "$ROOT/.." && pwd)/tools/trust_local.py\" --folder \"$MODS\" --id harness.nutrifruit-slim --dll NutrifruitSlimMod.dll"
