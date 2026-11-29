#!/usr/bin/env bash
# 等 Probably Stolen 退出后自动重新构建并部署（游戏运行时 CoffeeCraftMod.dll 被占用，无法覆盖）。
# 用法：bash scripts/deploy-when-closed.sh
#       bash scripts/deploy-when-closed.sh --now   # 游戏已关，立刻构建部署
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
GAME="${COFFEECRAFT_GAME_DIR:-/f/SteamLibrary/steamapps/common/Probably Stolen}"
DEST_WIN="F:\\SteamLibrary\\steamapps\\common\\Probably Stolen\\Mods\\CoffeeCraft"
EXE_NAME="Probably Stolen.exe"
DLL_NAME="CoffeeCraftMod.dll"

# Windows 侧 PowerShell（构建 + 部署都在 build.ps1 里）
PS="powershell"
command -v pwsh >/dev/null 2>&1 && PS="pwsh"

running() {
	tasklist 2>/dev/null | grep -qiF "$EXE_NAME"
}

if [ "${1:-}" = "--now" ]; then
	if running; then
		echo "REFUSED: $EXE_NAME is running; drop --now or close the game" >&2
		exit 2
	fi
	echo "game not running; deploying immediately"
else
	echo "waiting for $EXE_NAME to exit..."
	for _ in $(seq 1 720); do
		if ! running; then
			echo "game exited; deploying"
			break
		fi
		sleep 5
	done

	if running; then
		echo "TIMEOUT: game still running after 60 minutes; not deployed" >&2
		exit 1
	fi
fi

# 反复尝试构建+部署，直到 DLL 不再被占用
for attempt in $(seq 1 60); do
	if "$PS" -NoProfile -ExecutionPolicy Bypass -File "$ROOT/scripts/build.ps1"; then
		echo "deployed on attempt $attempt"
		ls -l "$GAME/Mods/CoffeeCraft/$DLL_NAME" 2>/dev/null || true
		exit 0
	fi
	echo "deploy attempt $attempt failed (dll still locked?); retrying in 5s"
	sleep 5
done

echo "GAVE UP: could not deploy to $DEST_WIN" >&2
exit 1
