#!/usr/bin/env bash
# 启动游戏、在 Mod 菜单里启用「水培芦苇保留有机废物模组」后运行本脚本，
# 确认 ModLoader 真的加载了 DLL、Harmony 打上了补丁、模组完成了初始化。
set -uo pipefail

LOG="${HYDROREED_MINERAL_LOG:-${USERPROFILE:-/c/Users/$USER}/AppData/LocalLow/Questing Goose Studio/Probably Stolen/Player.log}"

if [ ! -f "$LOG" ]; then
	echo "找不到 Player.log：$LOG" >&2
	exit 1
fi

echo "log: $LOG"
echo

line=$(grep -n "Loading: HydroreedMineralFilterMod.dll" "$LOG" | tail -1 | cut -d: -f1)
if [ -z "${line:-}" ]; then
	echo "没有找到 HydroreedMineralFilter 的加载记录。" >&2
	echo "检查：游戏是否在部署后重启过？模组是否已在 Mod 菜单里启用/审核通过？" >&2
	exit 2
fi

echo "== ModLoader 记录 =="
sed -n "${line},$((line + 2))p" "$LOG"

echo
echo "== 模组自身日志 =="
grep -n "Registered item hmf_mineral_module\|Network upgrade registered\|Daily refill registered\|Delivered .* organic-waste module" "$LOG" | tail -5 || echo "（没有找到模组日志）"

patched=$(sed -n "$((line + 1))p" "$LOG" | grep -oE "Harmony: [0-9]+" | grep -oE "[0-9]+" | head -1)
echo
if [ "${patched:-0}" -ge 2 ]; then
	echo "OK: 两处补丁都已应用（Harmony: ${patched} method(s) patched）"
	exit 0
fi

echo "警告：DLL 已加载但补丁数不是 2（Harmony: ${patched:-0}）——应为 2（ContinueGrowing + Purify）" >&2
exit 3
