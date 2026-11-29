# 编译 + 部署到本地游戏：build/CoffeeCraftMod.dll -> Mods/CoffeeCraft/
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$game = $env:COFFEECRAFT_GAME_DIR
if (-not $game) { $game = "F:\SteamLibrary\steamapps\common\Probably Stolen" }
$dest = Join-Path $game "Mods\CoffeeCraft"

dotnet build (Join-Path $root "CoffeeCraft.csproj") -c Release -o (Join-Path $root "build")
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

New-Item -ItemType Directory -Force $dest | Out-Null
Copy-Item (Join-Path $root "build\CoffeeCraftMod.dll") $dest -Force
Copy-Item (Join-Path $root "mod\*") $dest -Recurse -Force
Write-Host "deployed -> $dest"
Write-Host "改完 DLL 后进游戏若提示未审核，先关游戏再跑："
Write-Host "  python tools/trust_local.py --folder '$dest' --id harness.coffee-craft --dll CoffeeCraftMod.dll"
