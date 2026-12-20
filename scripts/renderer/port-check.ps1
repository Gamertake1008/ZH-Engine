# port-check.ps1
# One step of the renderer port: build, compare the picture with the unchanged
# build and count the Direct3D 8 terms left outside the backend
# (count-d3d-terms.py, group "Ziel"). Prints a short summary
# (a few lines), so a port round needs one call and little output.
#
#   .\scripts\renderer\port-check.ps1                 # build + compare + count
#   .\scripts\renderer\port-check.ps1 -NoBuild        # compare the last build again
#   .\scripts\renderer\port-check.ps1 -RefreshBase    # capture the reference pictures anew
#
# The reference pictures of the base executable are captured once and kept in
# $CacheDir: the base does not change, so every check runs the game only once.
# A frame that differs is captured a second time, then the base too; only a
# difference that repeats on both sides counts (one run in a while has different
# smoke or a flickering pixel, in the original exe as well; see the vault, DirectX11.md).
# Exit code: 0 = all frames identical, 1 = build failed, 2 = pictures differ.
param(
    [string] $GameDir = 'C:\Users\tanki\ZH-Engine-Test',
    [string] $BaseExe = 'generalszh-base.exe',
    [string] $PortExe = 'generalszh-port.exe',
    [string] $Replay = 'messung1.rep',
    [int[]] $Frames = @(300, 900, 1800, 3600, 5400, 7200, 9000),
    [string] $CacheDir = (Join-Path $env:LOCALAPPDATA 'ZH-Engine\port-check'),
    [string] $VcVars = 'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvarsall.bat',
    [switch] $NoBuild,
    [switch] $RefreshBase
)
$ErrorActionPreference = 'Stop'
$root = Resolve-Path (Join-Path $PSScriptRoot '..\..')
$imageDiff = Join-Path $root 'build\win32\Core\Release\imagediff.exe'
$builtExe = Join-Path $root 'build\win32\GeneralsMD\Release\generalszh.exe'
New-Item -ItemType Directory -Force $CacheDir | Out-Null

if (-not $NoBuild) {
    $log = Join-Path $CacheDir 'build.log'
    # All output goes to the log inside cmd: in Windows PowerShell 5.1 a native command
    # writing to stderr would stop the script (vcvarsall does that harmlessly).
    $cmd = "call `"$VcVars`" x86 >nul 2>&1 && cd /d `"$root`" && cmake --preset win32 >nul 2>&1 && cmake --build build/win32 --config Release --target z_generals -- -k 0 > `"$log`" 2>&1"
    cmd /c $cmd
    if ($LASTEXITCODE -ne 0) {
        Write-Host "BUILD FEHLER (Log: $log)"
        Select-String -Path $log -Pattern 'error C|error LNK|: error' | Select-Object -First 15 | ForEach-Object { $_.Line.Trim() }
        exit 1
    }
    Copy-Item $builtExe (Join-Path $GameDir $PortExe) -Force
    Write-Host 'Build: OK'
}

function Capture([string] $exe, [int[]] $frames, [string] $dir) {
    Remove-Item -Recurse -Force $dir -ErrorAction SilentlyContinue
    New-Item -ItemType Directory -Force $dir | Out-Null
    $list = ($frames | Sort-Object) -join ','
    $a = @('-win', '-xres', 1280, '-yres', 720, '-mute', '-noFPSLimit',
           '-replay', $Replay, '-captureFrames', $list, '-captureDir', $dir)
    Start-Process -FilePath (Join-Path $GameDir $exe) -ArgumentList $a -WorkingDirectory $GameDir -Wait | Out-Null
}

function Compare-Frames([int[]] $frames, [string] $portDir, [string] $refSub = 'base') {
    $bad = @()
    foreach ($f in $frames) {
        $name = 'frame_{0:D6}.bmp' -f $f
        $a = Join-Path $CacheDir "$refSub\$name"
        $b = Join-Path $portDir $name
        if (-not (Test-Path $b)) { $bad += [pscustomobject]@{ Frame = $f; Text = 'Bild fehlt' }; continue }
        $r = & $imageDiff $a $b --out (Join-Path $portDir "diff_$name") --tolerance 0 --max-bad-percent 0 2>&1 | Out-String
        if ($LASTEXITCODE -ne 0) { $bad += [pscustomobject]@{ Frame = $f; Text = ($r.Trim() -replace '\r?\n', ' ') } }
    }
    return , $bad
}

$baseDir = Join-Path $CacheDir 'base'
$haveBase = (Test-Path $baseDir) -and @($Frames | Where-Object { -not (Test-Path (Join-Path $baseDir ('frame_{0:D6}.bmp' -f $_))) }).Count -eq 0
if ($RefreshBase -or -not $haveBase) {
    Capture $BaseExe $Frames $baseDir
    Write-Host 'Referenzbilder neu aufgenommen'
}

$portDir = Join-Path $CacheDir 'port'
Capture $PortExe $Frames $portDir
$bad = Compare-Frames $Frames $portDir
if ($bad.Count -gt 0) {
    # Second run for the differing frames only: a difference must repeat.
    $retryDir = Join-Path $CacheDir 'port-retry'
    Capture $PortExe ($bad.Frame) $retryDir
    $bad = Compare-Frames ($bad.Frame) $retryDir
    $portDir = $retryDir
}
$notes = @()
if ($bad.Count -gt 0) {
    # The kept reference picture can itself be a rare outlier (a flicker happens in the
    # original exe too). Capture the base once more for these frames: a difference only
    # counts if the new base picture differs from the port as well.
    $baseRetry = Join-Path $CacheDir 'base-retry'
    Capture $BaseExe ($bad.Frame) $baseRetry
    $baseOdd = Compare-Frames ($bad.Frame) $baseRetry
    $notes = @($baseOdd | ForEach-Object { "Frame $($_.Frame): Referenzbild nicht wiederholbar (mit -RefreshBase neu aufnehmen)" })
    $bad = Compare-Frames ($bad.Frame) $retryDir 'base-retry'
}

$count = (& python (Join-Path $root 'scripts\renderer\count-d3d-terms.py') | Select-String '^Ziel').Line
if ($bad.Count -eq 0) {
    Write-Host "Bild: MATCH ($($Frames.Count) Frames, 0 Pixel anders)"
} else {
    Write-Host "Bild: ANDERS in $($bad.Count) von $($Frames.Count) Frames (Diff-Bilder: $portDir)"
    $bad | ForEach-Object { Write-Host "  Frame $($_.Frame): $($_.Text)" }
}
$notes | ForEach-Object { Write-Host "  Hinweis: $_" }
Write-Host "Zaehler: $count"
if ($bad.Count -gt 0) { exit 2 }
exit 0
