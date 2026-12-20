# multi-check.ps1
# Like port-check.ps1, but for many replays at once: every replay is captured with
# the base and the port executable, all game instances run side by side (-replay
# allows several instances), at most -MaxParallel at a time. Then each port picture
# is compared with its base picture (imagediff, tolerance 0, not a single pixel may
# differ). A differing frame is captured again with BOTH executables (a rare flicker
# happens in the original exe too) and only counts if the two new pictures differ as
# well; the report says which side did not repeat itself.
#
#   .\scripts\renderer\multi-check.ps1 -Runs 'messung1.rep=300,900,1800', 'pruefluecken\blitze.rep=576,6340'
#
# Does not build: run port-check.ps1 (or a build) first. One line per replay.
# -BaseArgs / -PortArgs: more arguments for that side's games, e.g. -PortArgs '-noBloom'
# (both: '-ignoreReplaySyncErrors' for replays recorded before a rule change).
# Exit code: 0 = all frames identical, 2 = pictures differ.
param(
    [Parameter(Mandatory = $true)] [string[]] $Runs,
    [string] $GameDir = 'C:\Users\tanki\ZH-Engine-Test',
    [string] $BaseExe = 'generalszh-base.exe',
    [string] $PortExe = 'generalszh-port.exe',
    [string] $OutDir = (Join-Path $env:LOCALAPPDATA 'ZH-Engine\multi-check'),
    [int] $MaxParallel = 6,
    [string[]] $BaseArgs = @(),
    [string[]] $PortArgs = @()
)
$ErrorActionPreference = 'Stop'
$root = Resolve-Path (Join-Path $PSScriptRoot '..\..')
$imageDiff = Join-Path $root 'build\win32\Core\Release\imagediff.exe'

$jobs = @()
foreach ($run in $Runs) {
    $replay, $list = $run.Split('=')
    $frames = @($list.Split(',') | ForEach-Object { [int]$_ } | Sort-Object)
    $name = [IO.Path]::GetFileNameWithoutExtension($replay)
    $jobs += [pscustomobject]@{ Name = $name; Replay = $replay; Frames = $frames; Dir = (Join-Path $OutDir $name) }
}

function Start-Capture([string] $exe, [string] $replay, [int[]] $frames, [string] $dir, [string[]] $extra) {
    Remove-Item -Recurse -Force $dir -ErrorAction SilentlyContinue
    New-Item -ItemType Directory -Force $dir | Out-Null
    $a = @('-win', '-xres', 1280, '-yres', 720, '-mute', '-noFPSLimit',
           '-replay', $replay, '-captureFrames', ($frames -join ','), '-captureDir', $dir) + $extra
    return Start-Process -FilePath (Join-Path $GameDir $exe) -ArgumentList $a -WorkingDirectory $GameDir -PassThru
}

# All captures as one queue, at most $MaxParallel game instances at a time.
function Invoke-Captures($list) {
    $running = @()
    foreach ($c in $list) {
        while (@($running | Where-Object { -not $_.HasExited }).Count -ge $MaxParallel) { Start-Sleep -Milliseconds 500 }
        $running += Start-Capture $c.Exe $c.Replay $c.Frames $c.Dir $c.Args
    }
    foreach ($p in $running) { $p.WaitForExit() }
}

function Compare-Frames($job, [int[]] $frames, [string] $portDir, [string] $refSub) {
    $bad = @()
    foreach ($f in $frames) {
        $file = 'frame_{0:D6}.bmp' -f $f
        $a = Join-Path $job.Dir "$refSub\$file"
        $b = Join-Path $portDir $file
        if (-not (Test-Path $a)) { $bad += [pscustomobject]@{ Frame = $f; Text = 'Referenzbild fehlt' }; continue }
        if (-not (Test-Path $b)) { $bad += [pscustomobject]@{ Frame = $f; Text = 'Bild fehlt' }; continue }
        $r = & $imageDiff $a $b --out (Join-Path $portDir "diff_$file") --tolerance 0 --max-bad-percent 0 2>&1 | Out-String
        if ($LASTEXITCODE -ne 0) { $bad += [pscustomobject]@{ Frame = $f; Text = ($r.Trim() -replace '\r?\n', ' ') } }
    }
    return , $bad
}

$start = Get-Date
$captures = @()
foreach ($j in $jobs) {
    $captures += [pscustomobject]@{ Exe = $BaseExe; Replay = $j.Replay; Frames = $j.Frames; Dir = (Join-Path $j.Dir 'base'); Args = $BaseArgs }
    $captures += [pscustomobject]@{ Exe = $PortExe; Replay = $j.Replay; Frames = $j.Frames; Dir = (Join-Path $j.Dir 'port'); Args = $PortArgs }
}
Invoke-Captures $captures

$retries = @()
foreach ($j in $jobs) {
    $j | Add-Member -NotePropertyName Bad -NotePropertyValue (Compare-Frames $j $j.Frames (Join-Path $j.Dir 'port') 'base') -Force
    if ($j.Bad.Count -gt 0) {
        # Either side can be the odd one (a rare flicker happens in the original exe too),
        # so both sides are captured again.
        $retries += [pscustomobject]@{ Exe = $BaseExe; Replay = $j.Replay; Frames = @($j.Bad.Frame); Dir = (Join-Path $j.Dir 'base-retry'); Args = $BaseArgs }
        $retries += [pscustomobject]@{ Exe = $PortExe; Replay = $j.Replay; Frames = @($j.Bad.Frame); Dir = (Join-Path $j.Dir 'port-retry'); Args = $PortArgs }
    }
}
if ($retries.Count -gt 0) {
    # A differing frame must repeat: capture those frames once more, base and port.
    Invoke-Captures $retries
    foreach ($j in $jobs) {
        if ($j.Bad.Count -gt 0) {
            $frames = @($j.Bad.Frame)
            # Which side did not repeat itself? Only for the report.
            # (assigned first: the function returns its list as one object, piping it
            # directly would give one empty entry for an empty list)
            $baseOdd = Compare-Frames $j $frames (Join-Path $j.Dir 'base-retry') 'base'
            $portOdd = Compare-Frames $j $frames (Join-Path $j.Dir 'port-retry') 'port'
            $j | Add-Member -NotePropertyName Unstable -NotePropertyValue @(
                ($baseOdd | ForEach-Object { "Frame $($_.Frame): Basis nicht wiederholbar" })
                ($portOdd | ForEach-Object { "Frame $($_.Frame): Port nicht wiederholbar" })
            ) -Force
            $j.Bad = Compare-Frames $j $frames (Join-Path $j.Dir 'port-retry') 'base-retry'
        }
    }
}

$fail = 0
foreach ($j in $jobs) {
    if ($j.Bad.Count -eq 0) {
        Write-Host "$($j.Name): MATCH ($($j.Frames.Count) Frames, 0 Pixel anders)"
    } else {
        $fail++
        Write-Host "$($j.Name): ANDERS in $($j.Bad.Count) von $($j.Frames.Count) Frames (Diff-Bilder: $($j.Dir))"
        $j.Bad | ForEach-Object { Write-Host "  Frame $($_.Frame): $($_.Text)" }
    }
    if ($j.PSObject.Properties['Unstable']) { $j.Unstable | ForEach-Object { Write-Host "  Hinweis: $_" } }
}
Write-Host ("Dauer: {0:N0} s, {1} Spiele, hoechstens {2} gleichzeitig" -f ((Get-Date) - $start).TotalSeconds, $captures.Count, $MaxParallel)
if ($fail -gt 0) { exit 2 }
exit 0
