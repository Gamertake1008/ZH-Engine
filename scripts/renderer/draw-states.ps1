# draw-states.ps1
# Records which render states, texture stage states, texture formats and shaders
# the game draws with (DrawStateLog, ZH_DRAWSTATE_LOG), for the measurement replays
# and the shell map / main menu. The Direct3D 11 renderer must reproduce every
# combination listed. Writes one file per run plus union.txt (all runs, most used
# first) into $OutDir.
#
#   .\scripts\renderer\draw-states.ps1          # uses the last build (port-check.ps1 builds)
param(
    [string] $GameDir = 'C:\Users\tanki\ZH-Engine-Test',
    [string] $Exe = 'generalszh-port.exe',
    [string] $OutDir = (Join-Path $env:LOCALAPPDATA 'ZH-Engine\drawstates'),
    [int] $TimeoutSeconds = 400
)
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force $OutDir | Out-Null

# name, replay ('' = no replay: shell map and main menu), last frame
$runs = @(
    @('messung1', 'messung1.rep', 9000),
    @('messung-wasser', 'messung-wasser.rep', 4800),
    @('menue', '', 900)
)
foreach ($run in $runs) {
    $log = Join-Path $OutDir "$($run[0]).txt"
    $env:ZH_DRAWSTATE_LOG = $log
    $a = @('-win', '-xres', 1280, '-yres', 720, '-mute', '-noFPSLimit',
           '-captureFrames', $run[2], '-captureDir', (Join-Path $OutDir "shots-$($run[0])"))
    # The menu without the intro videos: how far they get by the last frame depends on the
    # speed of the machine, and only the shell map behind the menu is of interest.
    if ($run[1] -ne '') { $a += @('-replay', $run[1]) } else { $a += '-nologo' }
    $p = Start-Process -FilePath (Join-Path $GameDir $Exe) -ArgumentList $a -WorkingDirectory $GameDir -PassThru
    if (-not $p.WaitForExit($TimeoutSeconds * 1000)) { $p.Kill(); Write-Host "$($run[0]): Zeit abgelaufen, abgebrochen" }
    $head = if (Test-Path $log) { Get-Content $log -TotalCount 1 } else { 'kein Protokoll' }
    Write-Host "$($run[0]): $head"
}
$env:ZH_DRAWSTATE_LOG = $null

# union of all runs
$sum = @{}
foreach ($run in $runs) {
    $log = Join-Path $OutDir "$($run[0]).txt"
    if (-not (Test-Path $log)) { continue }
    foreach ($line in Get-Content $log) {
        if ($line.StartsWith('#')) { continue }
        $parts = $line.Split("`t", 2)
        $sum[$parts[1]] = [int64]$sum[$parts[1]] + [int64]$parts[0]
    }
}
$union = Join-Path $OutDir 'union.txt'
$sum.GetEnumerator() | Sort-Object Value -Descending | ForEach-Object { "$($_.Value)`t$($_.Key)" } |
    Out-File -Encoding ascii $union
Write-Host "Zusammen: $($sum.Count) Kombinationen -> $union"
