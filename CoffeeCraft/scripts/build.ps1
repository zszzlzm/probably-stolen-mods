# 编译 + 部署到本地游戏：build/CoffeeCraftMod.dll -> Mods/CoffeeCraft/
#   pwsh -File scripts/build.ps1            本地版：带 M0 技术验证机 cc_probe
#   pwsh -File scripts/build.ps1 -NoProbe   发布版：cc_probe 整段不进 DLL（K-99）
param([switch]$NoProbe)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$game = $env:COFFEECRAFT_GAME_DIR
if (-not $game) { $game = "F:\SteamLibrary\steamapps\common\Probably Stolen" }
$dest = Join-Path $game "Mods\CoffeeCraft"

$probeArg = if ($NoProbe) { "-p:CoffeeProbe=false" } else { "-p:CoffeeProbe=true" }
dotnet build (Join-Path $root "CoffeeCraft.csproj") -c Release -o (Join-Path $root "build") $probeArg
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

New-Item -ItemType Directory -Force $dest | Out-Null
Copy-Item (Join-Path $root "build\CoffeeCraftMod.dll") $dest -Force
Copy-Item (Join-Path $root "mod\*") $dest -Recurse -Force
Write-Host ("deployed -> {0}  (probe={1})" -f $dest, (-not $NoProbe))
# tools/ 在仓库根，不在模组目录下（2026-12-02 修：原提示写 tools/trust_local.py 是相对当前目录，照着跑会报找不到文件）
$trust = Join-Path (Split-Path -Parent $root) "tools\trust_local.py"
Write-Host "改完 DLL 后进游戏若提示未审核，先关游戏再跑："
Write-Host "  python `"$trust`" --folder `"$dest`" --id harness.coffee-craft --dll CoffeeCraftMod.dll"
