<#
Stills of all three screens while rFactor 2 runs, for reviewing a lap afterwards.

    powershell -ExecutionPolicy Bypass -File windows\capture_lap.ps1 [-Every 2] [-Name run12]

One JPEG every -Every seconds (default 2): left, centre and right screens side by side, each
scaled to 1280 x 720 (3840 x 720 in all), in out\capture\<Name>_<time>\. Uses the Desktop
Duplication API (ffmpeg ddagrab), so the cost to the game is small. Waits for rFactor 2 to start and
stops by itself when it closes (it works in 60 s chunks, so nothing needs killing).

Turn Windows HDR off first (Win+Alt+B): with HDR on, the desktop is captured as linear light and
the stills come out washed out. rFactor 2 draws SDR, so nothing is lost in the game.

Screen order on this PC: ddagrab output 1 = left, 0 = centre, 2 = right (checked 8 Dec).
#>
param([double]$Every = 2, [string]$Name = "lap", [string]$Order = "1,0,2")

$ff = (Get-Command ffmpeg -ErrorAction SilentlyContinue).Source
if (-not $ff) {
    $ff = Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages" -Recurse -Filter ffmpeg.exe -ErrorAction SilentlyContinue |
          Select-Object -First 1 -ExpandProperty FullName
}
if (-not $ff) { throw "ffmpeg not found: winget install Gyan.FFmpeg" }

$root = Split-Path -Parent $PSScriptRoot
$dir = Join-Path $root ("out\capture\{0}_{1:yyyyMMdd_HHmm}" -f $Name, (Get-Date))
New-Item -ItemType Directory -Force $dir | Out-Null
$idx = $Order.Split(",")
$rate = "1/$Every"
$in = @()
$chains = @()
for ($k = 0; $k -lt 3; $k++) {
    $in += @("-f", "lavfi", "-i", "ddagrab=output_idx=$($idx[$k]):framerate=$($rate)")
    $chains += "[$k]hwdownload,format=bgra,scale=1280:720[s$k]"
}
$graph = ($chains -join ";") + ";[s0][s1][s2]hstack=inputs=3[v]"

Write-Host "waiting for rFactor 2 ..."
while (-not (Get-Process -Name "rFactor2*" -ErrorAction SilentlyContinue)) { Start-Sleep 2 }
Write-Host "capturing to $dir (one still every $Every s); stops when rFactor 2 closes"
$chunk = 0
while (Get-Process -Name "rFactor2*" -ErrorAction SilentlyContinue) {
    $chunk++
    $pattern = Join-Path $dir ("c{0:000}_%03d.jpg" -f $chunk)
    # chunk start time: still k of chunk c was taken about (k-1) * Every s after it (windows/lap_sheets.py
    # joins this with the lap distance logged by windows/rf2_state.py)
    Add-Content (Join-Path $dir "chunks.csv") ("{0},{1:yyyy-MM-ddTHH:mm:ss.fff},{2}" -f $chunk, (Get-Date), $Every)
    & $ff -hide_banner -loglevel error -y @in -filter_complex $graph -map "[v]" -t 60 -q:v 3 $pattern
}
$n = (Get-ChildItem $dir -Filter *.jpg).Count
Write-Host "done: $n stills in $dir"
