# dx8-dx11-compare.ps1
# Plays the same replays with the Direct3D 8 exe and the Direct3D 11 exe, captures the same
# logic frames (-captureFrames) and compares every pair strictly (imagediff, tolerance 0).
# Each exe captures every replay twice (1 and 2), so the table also says whether a side is
# stable on its own: a DX8-DX11 difference only means something if DX8-1 = DX8-2 and
# DX11-1 = DX11-2.
#
# The Direct3D 8 renderer was deleted after the port. The Direct3D 8 side is the last one,
# kept as a file (engine dx11 8ae035f9b, generalszh.exe of that build, copied into the game
# folder as generalszh-dx8-8ae035f9b.exe); the Direct3D 11 side is the current generalszh.exe.
#
#   .\scripts\renderer\dx8-dx11-compare.ps1 -GameDir D:\ZH-Engine-Test -Dx8Exe generalszh-dx8-8ae035f9b.exe -Dx11Exe generalszh.exe
#   .\scripts\renderer\dx8-dx11-compare.ps1 ... -Runs 'pruefluecken\messung1.rep=300,900'
#
# Without -Runs the eleven test replays of the Pruefluecken list are used (78 frames).
# The DX11 side runs with ZH_D3D11_LOG, one log per game; every 'missing:' line of all logs is
# listed once at the end. A game that does not end within -TimeoutMinutes is stopped (a crash
# dialog would otherwise wait forever), its frames count as missing.
# Writes the table also as Markdown to <OutDir>\tabelle.md.
# Exit code: 0 = all frames identical, 2 = pictures differ or are missing.
#
# Note for NVIDIA: the Direct3D 8 renderer loads DXT1 textures as DXT2 on NVIDIA
# (dx8caps.cpp of the deleted renderer, Vendor_Specific_Hacks), whose colour block is always read with four colours.
# The game's DXT1 files use the three-colour mode a lot, so on NVIDIA the DX8 picture differs
# from AMD. Read DX8-DX11 differences on NVIDIA with that in mind.
param(
    [string] $GameDir = 'D:\ZH-Engine-Test',
    [string] $Dx8Exe = 'generalszh-dx8-8ae035f9b.exe',
    [string] $Dx11Exe = 'generalszh.exe',
    [string[]] $Runs,
    [string] $OutDir = (Join-Path $env:LOCALAPPDATA 'ZH-Engine\dx8-dx11-compare'),
    [int] $MaxParallel = 12,
    [int] $TimeoutMinutes = 20,
    # A game that writes no new frame for this long is stopped: the replay has ended early
    # (back in the menu) or the game hangs. Its remaining frames count as missing.
    # Before its first frame a game gets FirstFrameMinutes (loading, big replays).
    [int] $StallMinutes = 5,
    [int] $FirstFrameMinutes = 10,
    # More game arguments, e.g. -ignoreReplaySyncErrors for replays recorded before the
    # retail switch was turned off (they mismatch, and a mismatch pauses the game).
    [string[]] $ExtraArgs = @(),
    # imagediff of a win32 build; default: the one in this checkout
    [string] $ImageDiff
)
$ErrorActionPreference = 'Stop'
$root = Resolve-Path (Join-Path $PSScriptRoot '..\..')
$imageDiff = if ($ImageDiff) { $ImageDiff } else { Join-Path $root 'build\win32\Core\Release\imagediff.exe' }
if (-not (Test-Path $imageDiff)) { throw "imagediff fehlt: $imageDiff (erst bauen)" }
if (Get-Process generalszh* -ErrorAction SilentlyContinue) { throw 'Es laeuft schon ein Spiel (Optionsdateien der Instanzen).' }

if (-not $Runs) {
    $Runs = 'pruefluecken\messung1.rep=300,900,1800,3600,5400,7200,9000',
            'pruefluecken\messung-wasser.rep=600,1200,1800,2400,3000,3600,4200,4800',
            'pruefluecken\bitter-winter.rep=300,900,1200,1800,2100',
            'pruefluecken\blitze.rep=576,1358,2136,6340,7000,8000',
            'pruefluecken\emp-patriot.rep=3600,3750,5850,6000,6750,7050,7800',
            'pruefluecken\lights-out.rep=300,2100,2400,4200,5400,5700,6000',
            'pruefluecken\tournament-city.rep=2100,3300,5100,5260,5400,6900,9900,10200,11400,12600,13500',
            'pruefluecken\wellen.rep=60,80,100,120,140,160',
            'pruefluecken\winding-river.rep=600,900,1500,2100,2400',
            'pruefluecken\textur-schatten.rep=1550,5400,6900,7100,7500,7800,8500,9000,9500,9900',
            'pruefluecken\acht-farben-2.rep=5648,10195,12300,12509,12760,14023'
}

$jobs = foreach ($run in $Runs) {
    $replay, $list = $run.Split('=')
    [pscustomobject]@{
        Name = [IO.Path]::GetFileNameWithoutExtension($replay); Replay = $replay
        Frames = @($list.Split(',') | ForEach-Object { [int]$_ } | Sort-Object)
    }
}

Remove-Item -Recurse -Force $OutDir -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force $OutDir | Out-Null
$sides = @(
    [pscustomobject]@{ Key = 'dx8-1'; Exe = $Dx8Exe; Log = $false },
    [pscustomobject]@{ Key = 'dx8-2'; Exe = $Dx8Exe; Log = $false },
    [pscustomobject]@{ Key = 'dx11-1'; Exe = $Dx11Exe; Log = $true },
    [pscustomobject]@{ Key = 'dx11-2'; Exe = $Dx11Exe; Log = $true })

$start = Get-Date
$running = @()
$exitCodes = @{}
# Stops every running game whose newest frame is older than StallMinutes (before the first
# frame: FirstFrameMinutes after the start), or that has run longer than TimeoutMinutes.
function Stop-Stalled {
    foreach ($r in $running) {
        if ($r.P.HasExited) { continue }
        $newest = Get-ChildItem $r.Dir -Filter *.bmp -ErrorAction SilentlyContinue | Sort-Object LastWriteTime | Select-Object -Last 1
        $why = $null
        if ($newest) { if (((Get-Date) - $newest.LastWriteTime).TotalMinutes -ge $StallMinutes) { $why = 'kein neues Bild' } }
        elseif (((Get-Date) - $r.Started).TotalMinutes -ge $FirstFrameMinutes) { $why = 'kein erstes Bild' }
        if (-not $why -and ((Get-Date) - $r.Started).TotalMinutes -ge $TimeoutMinutes) { $why = 'Zeitlimit' }
        if ($why) {
            Stop-Process -Id $r.P.Id -Force -ErrorAction SilentlyContinue
            $script:exitCodes[$r.Key] = $why
            Write-Host "$($r.Key): beendet ($why)"
        }
    }
}
foreach ($j in $jobs) {
    foreach ($s in $sides) {
        while (@($running | Where-Object { -not $_.P.HasExited }).Count -ge $MaxParallel) { Stop-Stalled; Start-Sleep -Milliseconds 500 }
        $dir = Join-Path $OutDir "$($j.Name)\$($s.Key)"
        New-Item -ItemType Directory -Force $dir | Out-Null
        if ($s.Log) { $env:ZH_D3D11_LOG = Join-Path $OutDir "$($j.Name)\$($s.Key).d3d11.log" }
        $a = @('-win', '-xres', 1280, '-yres', 720, '-mute', '-noFPSLimit',
               '-replay', $j.Replay, '-captureFrames', ($j.Frames -join ','), '-captureDir', $dir) + $ExtraArgs
        $p = Start-Process -FilePath (Join-Path $GameDir $s.Exe) -ArgumentList $a -WorkingDirectory $GameDir -PassThru
        Remove-Item Env:ZH_D3D11_LOG -ErrorAction SilentlyContinue
        $running += [pscustomobject]@{ P = $p; Key = "$($j.Name)/$($s.Key)"; Started = Get-Date; Dir = $dir }
    }
}
while (@($running | Where-Object { -not $_.P.HasExited }).Count -gt 0) { Stop-Stalled; Start-Sleep -Milliseconds 500 }
foreach ($r in $running) {
    $r.P.WaitForExit()
    if (-not $exitCodes.ContainsKey($r.Key)) { $exitCodes[$r.Key] = $r.P.ExitCode }
}

function Get-BadPixels([string] $a, [string] $b, [string] $diffOut) {
    if (-not (Test-Path $a) -or -not (Test-Path $b)) { return 'fehlt' }
    $r = & $imageDiff $a $b --out $diffOut --tolerance 0 --max-bad-percent 0 2>&1 | Out-String
    if ($r -match 'bad=(\d+)') { return [int]$Matches[1] }
    return 'Fehler'
}

$rows = @()
$fail = 0
foreach ($j in $jobs) {
    foreach ($f in $j.Frames) {
        $file = 'frame_{0:D6}.bmp' -f $f
        $d = Join-Path $OutDir $j.Name
        $row = [pscustomobject]@{
            Replay = $j.Name; Frame = $f
            Dx8 = Get-BadPixels "$d\dx8-1\$file" "$d\dx8-2\$file" "$d\diff-dx8_$file"
            Dx11 = Get-BadPixels "$d\dx11-1\$file" "$d\dx11-2\$file" "$d\diff-dx11_$file"
            Anders = Get-BadPixels "$d\dx8-1\$file" "$d\dx11-1\$file" "$d\diff_$file"
        }
        if ($row.Anders -ne 0) { $fail++ }
        $rows += $row
    }
}

$missing = @{}
Get-ChildItem $OutDir -Recurse -Filter '*.d3d11.log' -ErrorAction SilentlyContinue | ForEach-Object {
    Select-String -Path $_.FullName -Pattern 'missing:' | ForEach-Object {
        $t = $_.Line.Trim(); if (-not $missing.ContainsKey($t)) { $missing[$t] = 0 }; $missing[$t]++
    }
}

$md = @('| Replay | Frame | Pixel anders (DX8 gegen DX11) | DX8 gegen sich | DX11 gegen sich |', '|---|---|---|---|---|')
$md += $rows | ForEach-Object { "| $($_.Replay) | $($_.Frame) | $($_.Anders) | $($_.Dx8) | $($_.Dx11) |" }
$md += ''
$md += '| Spiel | Exit |'
$md += '|---|---|'
$md += $exitCodes.Keys | Sort-Object | ForEach-Object { "| $_ | $($exitCodes[$_]) |" }
if ($missing.Count -gt 0) {
    $md += ''
    $md += 'missing-Zeilen der DX11-Protokolle (Anzahl Spiele):'
    $md += $missing.Keys | Sort-Object | ForEach-Object { "- $_ ($($missing[$_]))" }
}
$md | Set-Content -Encoding utf8 (Join-Path $OutDir 'tabelle.md')
$md | ForEach-Object { Write-Host $_ }
$same = @($rows | Where-Object { $_.Anders -eq 0 }).Count
Write-Host ("{0} von {1} Bildern gleich. Dauer {2:N0} s. Tabelle: {3}" -f $same, $rows.Count, ((Get-Date) - $start).TotalSeconds, (Join-Path $OutDir 'tabelle.md'))
if ($fail -gt 0) { exit 2 }
exit 0
