#!/usr/bin/env bash
# 启动游戏、在 Mod 菜单里启用「垃圾订购」后运行本脚本，
# 确认 ModLoader 真的加载了 DLL、模组完成了初始化、人脉网络卡注册成功。
set -uo pipefail

LOG="${JUNK_ORDER_LOG:-${USERPROFILE:-/c/Users/$USER}/AppData/LocalLow/Questing Goose Studio/Probably Stolen/Player.log}"

if [ ! -f "$LOG" ]; then
	echo "找不到 Player.log：$LOG" >&2
	exit 1
fi

echo "log: $LOG"
echo

line=$(grep -n "Loading: JunkOrderMod.dll" "$LOG" | tail -1 | cut -d: -f1)
if [ -z "${line:-}" ]; then
	echo "没有找到 JunkOrder 的加载记录。" >&2
	echo "检查：游戏是否在部署后重启过？模组是否已在 Mod 菜单里启用/审核通过？" >&2
	exit 2
fi

echo "== ModLoader 记录 =="
sed -n "${line},$((line + 2))p" "$LOG"

echo
echo "== 模组自身日志 =="
grep -n "Network upgrade registered\|order delivered\|delivery:" "$LOG" | tail -5 || echo "（没有找到模组日志）"

echo
if grep -q "Network upgrade registered" "$LOG"; then
	echo "OK: 人脉网络卡已注册"
	exit 0
fi

echo "警告：DLL 已加载但没有注册人脉网络卡（看上面 ModLoader 记录里有没有异常）" >&2
exit 3
