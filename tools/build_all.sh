#!/usr/bin/env bash
# 游戏更新后的一次性体检：对指定 Managed 目录重编全部 11 个模组。
#
# 为什么先跑这个：11 个模组的游戏侧触点里，绝大多数是用 typeof()/nameof() 绑的，
# 更新后类型、成员、签名只要有一个变了，dotnet build 就会当场报错并指到行号。
# 这一步把「要不要慌」变成一张 PASS/FAIL 表，成本约两分钟。
#
# 用法：
#   bash tools/build_all.sh                                  # 用当前安装的游戏
#   bash tools/build_all.sh "/f/.../0.47/Managed"            # 用指定目录（比如更新前另存的一份）
#   bash tools/build_all.sh "" --keep                        # 保留产物，便于反编译核对
#
# 退出码：0 = 全部编译通过；1 = 至少一个模组失败。
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEFAULT_MANAGED="/f/SteamLibrary/steamapps/common/Probably Stolen/Probably Stolen_Data/Managed"
MODE="${1:-}"
if [ -n "$MODE" ] && [ -d "$MODE" ]; then
	MANAGED="$MODE"
	shift
else
	MANAGED="${GAME_MANAGED:-$DEFAULT_MANAGED}"
fi
OUT="${COMPAT_OUT:-$ROOT/tmp/compat-build}"

if [ ! -f "$MANAGED/Assembly-CSharp.dll" ]; then
	echo "找不到 $MANAGED/Assembly-CSharp.dll" >&2
	echo "用法: bash tools/build_all.sh <Managed 目录>" >&2
	exit 2
fi

echo "game assemblies: $MANAGED"
echo "Assembly-CSharp.dll sha256: $(sha256sum "$MANAGED/Assembly-CSharp.dll" | cut -c1-16)…"
echo "output: $OUT"
echo

mkdir -p "$OUT"
declare -a RESULTS=()
FAIL=0

for proj in "$ROOT"/*/*.csproj; do
	name="$(basename "$(dirname "$proj")")"
	case "$name" in
		probably_stolen_decomp) continue ;;   # 反编译工程，不是模组
	esac
	log="$OUT/$name.build.log"
	if DOTNET_CLI_UI_LANGUAGE=en dotnet build "$proj" -c Release \
			-o "$OUT/$name" -p:GameManaged="$MANAGED" -v:minimal \
			-nologo >"$log" 2>&1; then
		RESULTS+=("PASS  $name")
	else
		RESULTS+=("FAIL  $name")
		FAIL=$((FAIL + 1))
	fi
done

echo "================ 结果 ================"
printf '%s\n' "${RESULTS[@]}"
echo "======================================"

if [ "$FAIL" -ne 0 ]; then
	echo
	echo "失败的编译错误（CS#### 那一行就是触点，行号指向模组源码）："
	for r in "${RESULTS[@]}"; do
		case "$r" in
			FAIL*)
				name="${r#FAIL  }"
				echo "--- $name ---"
				grep -E ": error CS[0-9]+" "$OUT/$name.build.log" | sed 's/.*src\///' | sort -u | head -8
				;;
		esac
	done
	echo
	echo "读法：CS0246/CS0117 = 类型或成员没了；CS7036 = 签名变了（参数个数）；
CS1061 = 成员被改名；这些都必须改源码。只有 warning 不算失败。"
	exit 1
fi

echo
echo "全部编译通过。注意这只是第一关：编译过 ≠ 补丁打得上，"
echo "字符串形式的补丁目标（HarmonyPatch(typeof(X), \"方法名\")）编译期查不出来，"
echo "要看游戏日志里的 [ModLoader] / Harmony 行。详见 docs/UPDATE-PLAYBOOK.md。"

if [ "${1:-}" != "--keep" ] && [ "${COMPAT_OUT:-}" = "" ]; then
	echo "（产物在 $OUT，不想要可以删）"
fi
