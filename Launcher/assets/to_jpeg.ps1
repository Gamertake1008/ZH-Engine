# SPDX-License-Identifier: GPL-3.0-or-later
# Turns the PNG files from make_backgrounds.py into the JPEG files the launcher builds in.
#   powershell -File to_jpeg.ps1 <png-folder> <jpeg-folder>
param([string]$From, [string]$To)
Add-Type -AssemblyName System.Drawing
$codec = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq 'image/jpeg' }
$params = New-Object System.Drawing.Imaging.EncoderParameters 1
$params.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality), 88L
Get-ChildItem (Join-Path $From 'background-*.png') | ForEach-Object {
    $image = [System.Drawing.Image]::FromFile($_.FullName)
    $target = Join-Path $To ($_.BaseName + '.jpg')
    $image.Save($target, $codec, $params)
    $image.Dispose()
    $target
}
