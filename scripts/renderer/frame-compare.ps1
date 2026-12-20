# frame-compare.ps1
# Plays one replay with two game executables, saves the picture at the given logic
# frames (-captureFrames) and compares each pair with imagediff.
# Used to prove that a renderer change does not change the picture (old build against
# new build), and later to compare the Direct3D 8 and Direct3D 11 renderers.
#
#   .\frame-compare.ps1 -GameDir C:\Games\ZH -ExeA generalszh.exe -ExeB generalszh-new.exe `
#       -Replay messung1.rep -Frames 300,900,1800 -ImageDiff ..\..\build\win32\Core\Release\imagediff.exe
#
# The replay is looked up like -replay does (the Replays folder of the user data).
# Exit code 0 = all frames identical within the tolerance.
param(
    [Parameter(Mandatory)] [string] $GameDir,
    [Parameter(Mandatory)] [string] $ExeA,
    [Parameter(Mandatory)] [string] $ExeB,
    [Parameter(Mandatory)] [string] $Replay,
    [Parameter(Mandatory)] [int[]] $Frames,
    [Parameter(Mandatory)] [string] $ImageDiff,
    [string] $OutDir = (Join-Path $env:TEMP 'frame-compare'),
    [int] $Width = 1280,
    [int] $Height = 720,
    [int] $Tolerance = 0,
    # share of differing pixels imagediff lets pass; without it imagediff allows 0.5 %
    [double] $MaxBadPercent = 0
)
$ErrorActionPreference = 'Stop'
$frameList = ($Frames | Sort-Object) -join ','
$failed = 0
foreach ($side in 'A', 'B') {
    $exe = if ($side -eq 'A') { $ExeA } else { $ExeB }
    $dir = Join-Path $OutDir $side
    Remove-Item -Recurse -Force $dir -ErrorAction SilentlyContinue
    New-Item -ItemType Directory -Force $dir | Out-Null
    $args = @('-win', '-xres', $Width, '-yres', $Height, '-mute', '-noFPSLimit',
              '-replay', $Replay, '-captureFrames', $frameList, '-captureDir', $dir)
    $p = Start-Process -FilePath (Join-Path $GameDir $exe) -ArgumentList $args -WorkingDirectory $GameDir -PassThru -Wait
    Write-Host "$side ($exe): Exit $($p.ExitCode)"
}
foreach ($f in $Frames) {
    $name = 'frame_{0:D6}.bmp' -f $f
    $a = Join-Path $OutDir "A\$name"
    $b = Join-Path $OutDir "B\$name"
    if (-not (Test-Path $a) -or -not (Test-Path $b)) {
        Write-Host "Frame ${f}: Bild fehlt"
        $failed++
        continue
    }
    $result = & $ImageDiff $a $b --out (Join-Path $OutDir "diff_$name") --tolerance $Tolerance --max-bad-percent $MaxBadPercent 2>&1 | Out-String
    Write-Host "Frame ${f}: $($result.Trim() -replace '\r?\n', ' | ')"
    if ($LASTEXITCODE -ne 0) { $failed++ }
}
exit $failed
