# 一次跑完 M0 复跑的「机器那半边」：构建 -> 部署 -> 重签 -> 启动游戏 -> 等自检报告 -> 判卷。
# 人手只做三件事：载入存档、按 F9、点「自检：技术验证机」。
#
#   pwsh -File scripts/test-m0.ps1                 # 全自动到「等报告」
#   pwsh -File scripts/test-m0.ps1 -NoLaunch       # 游戏已开：跳过部署，只等报告
#   pwsh -File scripts/test-m0.ps1 -ViaSteam       # 走 Steam 启动（默认直接跑 exe）
#   pwsh -File scripts/test-m0.ps1 -TimeoutSec 60  # 缩短等待
#
# 退出码：0 = 报告 PASS，1 = 报告 FAIL / 超时，2 = 部署或重签失败。
# 输出一律英文：控制台是 GBK，中文会花。
param(
    [switch]$NoLaunch,
    [switch]$ViaSteam,
    [int]$TimeoutSec = 900
)

$ErrorActionPreference = 'Stop'

$root     = Split-Path -Parent $PSScriptRoot
$game     = $env:COFFEECRAFT_GAME_DIR
if (-not $game) { $game = 'F:\SteamLibrary\steamapps\common\Probably Stolen' }
$exe      = Join-Path $game 'Probably Stolen.exe'
$modDir   = Join-Path $game 'Mods\CoffeeCraft'
$modId    = 'harness.coffee-craft'
$storage  = Join-Path $env:USERPROFILE 'AppData\LocalLow\Questing Goose Studio\Probably Stolen'
$playerLog = Join-Path $storage 'Player.log'

function Test-GameRunning {
    [bool](Get-Process -Name 'Probably Stolen' -ErrorAction SilentlyContinue)
}

# ModData 下的目录名不是 modId 原样：点会变下划线（harness_coffee-craft）。
# 别拼路径，直接找最新的那份自检报告——探针写 selftest.txt，烘焙机写 roastselftest.txt。
function Find-Report {
    $base = Join-Path $storage 'ModData'
    if (-not (Test-Path $base)) { return $null }
    Get-ChildItem $base -Recurse -File -Include 'selftest.txt', 'roastselftest.txt', 'grindselftest.txt' -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending |
        Select-Object -First 1
}

function Find-Python {
    $cands = @()
    if ($env:COFFEECRAFT_PYTHON) { $cands += $env:COFFEECRAFT_PYTHON }
    $cands += (Join-Path $env:USERPROFILE '.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe')
    foreach ($n in 'python', 'python3') {
        $c = Get-Command $n -ErrorAction SilentlyContinue
        if ($c) { $cands += $c.Source }
    }
    foreach ($c in $cands) {
        if (-not $c -or -not (Test-Path $c)) { continue }
        # 微软商店的 python 存根会直接退出，用一次真实调用把它筛掉
        $v = & $c -c "import sys;print(sys.version_info[0])" 2>$null
        if ("$v".Trim() -eq '3') { return $c }
    }
    return $null
}

function Show-Tail([string]$path, [string]$pattern, [int]$n) {
    if (-not (Test-Path $path)) { return }
    $hits = Select-String -Path $path -Pattern $pattern -ErrorAction SilentlyContinue |
            Select-Object -Last $n
    if ($hits) {
        Write-Host "--- last $($hits.Count) lines matching /$pattern/ in $(Split-Path -Leaf $path) ---"
        $hits | ForEach-Object { Write-Host $_.Line }
    }
}

$startedAt = Get-Date
Write-Host "coffeecraft M0 test @ $($startedAt.ToString('yyyy-MM-dd HH:mm:ss'))"
Write-Host "game dir : $game"

if (Test-GameRunning) {
    if ($NoLaunch) {
        Write-Host "state    : game running, -NoLaunch -> skip build/deploy/trust, wait for report"
    } else {
        Write-Host "state    : game running -> skip build/deploy/trust (dll is locked), wait for report"
        Write-Host "hint     : deploy needs the game closed; run again after closing it"
    }
} else {
    Write-Host "state    : game not running -> deploy"
    & (Join-Path $root 'scripts\build.ps1')
    if ($LASTEXITCODE -ne 0) { Write-Host "FAIL: build/deploy exited $LASTEXITCODE"; exit 2 }

    # 改代码 / 改 mod 目录里任何文件才会换哈希；同源重编不换（照签一并无坏处）
    $py = Find-Python
    # tools/ 在仓库根（$root 的上一级），不在模组目录下
    $trust = Join-Path (Split-Path -Parent $root) 'tools\trust_local.py'
    if (-not $py) {
        Write-Host "FAIL: no python3 found, cannot re-trust the mod."
        Write-Host "      set `$env:COFFEECRAFT_PYTHON, or run manually:"
        Write-Host "      python `"$trust`" --folder `"$modDir`" --id $modId --dll CoffeeCraftMod.dll"
        exit 2
    }
    & $py $trust --folder $modDir --id $modId --dll CoffeeCraftMod.dll
    if ($LASTEXITCODE -ne 0) { Write-Host "FAIL: trust_local.py exited $LASTEXITCODE"; exit 2 }

    if (-not $NoLaunch) {
        if ($ViaSteam) {
            Write-Host "launch   : steam://rungameid/4348910"
            Start-Process 'steam://rungameid/4348910'
        } else {
            Write-Host "launch   : $exe"
            Start-Process -FilePath $exe -WorkingDirectory $game
        }
    }
}

Write-Host "waiting  : for a selftest.txt newer than $($startedAt.ToString('HH:mm:ss')) (timeout ${TimeoutSec}s)"
Write-Host "do now   : load a save -> F9 -> Spawn -> selftest machine"

$deadline = (Get-Date).AddSeconds($TimeoutSec)
$fresh = $null
while ((Get-Date) -lt $deadline) {
    $cand = Find-Report
    if ($cand -and $cand.LastWriteTime -gt $startedAt) { $fresh = $cand; break }
    Start-Sleep -Seconds 3
}

if (-not $fresh) {
    Write-Host "TIMEOUT: no fresh selftest.txt in ${TimeoutSec}s"
    Show-Tail $playerLog '\[CoffeeCraft\]' 25
    exit 1
}

$report = $fresh.FullName
Write-Host ""
Write-Host "--- $report ($($fresh.LastWriteTime.ToString('HH:mm:ss'))) ---"
$lines = Get-Content $report -Encoding UTF8
$lines | ForEach-Object { Write-Host $_ }
Write-Host ""

$result = $lines | Where-Object { $_ -match '^RESULT' } | Select-Object -First 1
Show-Tail $playerLog '\[CoffeeCraft\]' 12

if ($result -and $result -match 'PASS') {
    Write-Host "VERDICT  : PASS"
    exit 0
}
Write-Host "VERDICT  : FAIL ($result)"
exit 1
