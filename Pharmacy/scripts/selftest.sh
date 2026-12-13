#!/usr/bin/env bash
# 治愈凝胶游戏内实测：构建 -> 部署 -> 重签 -> 写 flag -> 启动游戏 -> 等 selftest.txt -> 判卷。
#
# 人手只做一件事：进游戏载入存档（或开新游戏）；读档那一下没跑的话，
# 开闸进店那天也会补跑（OnShutterOpenedLate 兑底）。
#
# 退出码：0 = 报告 RESULT PASS，1 = FAIL / 超时，2 = 构建/重签失败。
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
GAME="${PHARMACY_GAME_DIR:-/f/SteamLibrary/steamapps/common/Probably Stolen}"
MODS="$GAME/Mods/Pharmacy"
MOD_ID="harness.district-pharmacy"
FOLDER="${MOD_ID//./_}"          # ModData 目录名：点变下划线
SAVE_DIR="${PS_SAVE_DIR:-$HOME/AppData/LocalLow/Questing Goose Studio/Probably Stolen}"
DATA="$SAVE_DIR/ModData/$FOLDER"
FLAG="$DATA/selftest.flag"
REPORT="$DATA/selftest.txt"
LOG="$SAVE_DIR/Player.log"
TIMEOUT="${SELFTEST_TIMEOUT:-600}"

if tasklist 2>/dev/null | grep -qi "Probably Stolen"; then
	echo "游戏还在运行。先关掉游戏，否则 DLL 被锁、SaveFile.es3 也会被覆写。" >&2
	exit 1
fi

echo "== build/deploy =="
bash "$ROOT/scripts/build.sh"

# 重签：游戏校验 mod 指纹，改了 dll 要往 SaveFile.es3 写 trust 记录（只游戏关闭时跑）
PY=""
for c in "${PHARMACY_PYTHON:-}" "$HOME/.py-runtime/python/python.exe" \
	"$(command -v python3 2>/dev/null || true)" "$(command -v python 2>/dev/null || true)"; do
	[ -n "$c" ] && [ -f "$c" ] || continue
	if "$c" -c "import sys; sys.exit(0 if sys.version_info[0] == 3 else 1)" >/dev/null 2>&1; then
		PY="$c"
		break
	fi
done
if [ -z "$PY" ]; then
	echo "找不到可用的 python3，无法重签。" >&2
	exit 2
fi
"$PY" "$ROOT/../tools/trust_local.py" --folder "$MODS" --id "$MOD_ID" --dll PharmacyMod.dll

rm -f "$REPORT" "$FLAG"
mkdir -p "$DATA"
printf 'pharmacy-selftest\n' > "$FLAG"
echo "flag: $FLAG"

echo "== launch =="
WIN_EXE="$(cygpath -w "$GAME/Probably Stolen.exe" 2>/dev/null || echo "$GAME/Probably Stolen.exe")"
powershell.exe -NoProfile -Command "Start-Process '$WIN_EXE'" >/dev/null 2>&1 || true

echo "等待 selftest.txt（${TIMEOUT}s）。"
echo "人手：载入存档或开新游戏即可；没跑就开闸进店一次。"
for _ in $(seq 1 "$((TIMEOUT / 2))"); do
	if [ -f "$REPORT" ]; then
		echo
		echo "== report =="
		cat "$REPORT"
		echo
		if grep -q "^RESULT PASS" "$REPORT"; then
			echo "VERDICT : PASS"
			exit 0
		fi
		echo "VERDICT : FAIL" >&2
		exit 1
	fi
	sleep 2
done

echo "超时：没等到报告。" >&2
if [ -f "$LOG" ]; then
	echo "== Player.log tail ==" >&2
	tail -40 "$LOG" >&2
fi
exit 1