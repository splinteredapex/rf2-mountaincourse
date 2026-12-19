<#
Stills of all three screens while rFactor 2 runs, for reviewing a lap afterwards.

    powershell -ExecutionPolicy Bypass -File windows\capture_lap.ps1 [-Every 2] [-Name run12]

One JPEG every -Every seconds (default 2): left, centre and right screens side by side, each
scaled to 1280 x 720 (3840 x 720 in all), in out\capture\<Name>_<time>\. Uses the Desktop
Duplication API (ffmpeg ddagrab), so the cost to the game is small. Waits for rFactor 2 to start and
stops by itself when it closes (it works in 60 s chunks, so nothing needs killing).

HDR. Without -Hdr the desktop is grabbed as 8 bits: turn Windows HDR off first (Win+Alt+B), or the
stills come out washed out. With -Hdr (T-088, 18 Dec 2026) Windows HDR stays ON: each screen is grabbed
as it is composed (linear light, 16-bit float, 1.0 = 80 nits), divided by the SDR white level
(-SdrWhite, nits: Settings > Display > HDR > "SDR content brightness"; windows/testbed.py reads it) and
written as normal sRGB, so a still shows what an SDR screen would. The float frames go through
libplacebo because ffmpeg's own converter clips them at 1.0, which is what washed the stills out.
ESTIMATED until windows/hdr_capture_test.py has passed on the real desktop: the chain is within 2 levels
on a made-up frame, but no HDR desktop frame has been through it yet.

Screen order on this PC: ddagrab output 1 = left, 0 = centre, 2 = right (checked 8 Dec).

The three screens of one still are taken together (13 Dec 2026, capture review 0.19.2: about half the
side screens repeated the previous still, rotating one stale screen in three). Up to 0.19.2 each screen
was its own ddagrab at 1/Every fps, each on its own clock, and hstack put out a still whenever any one
screen had a new frame, with the other two as they were up to Every s before; the image muxer then kept
one in Every s. Now each screen is grabbed -Grab times a second, stamped with the wall clock in its own
input, and the fps filter keeps the last frame at or before each Every-s tick of a clock shared by all
three; hstack joins frames of the same tick only. So the screens of a still are at most 1/Grab s apart
(0.1 s), only one frame per tick is copied off the GPU, and still k of chunk c is the tick
chunk start + (k-1) * Every s (file numbers are ticks, so a tick missed at a chunk start is skipped,
not filled with a copy).
#>
param([double]$Every = 2, [string]$Name = "lap", [string]$Order = "1,0,2", [double]$Grab = 10,
      [switch]$Hdr, [double]$SdrWhite = 240)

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
$inv = [System.Globalization.CultureInfo]::InvariantCulture
# one screen's frame -> 1280 x 720 sRGB. The same text is in windows/hdr_capture_test.py (hdr_chain): keep them alike.
$one = "hwdownload,format=bgra,scale=1280:720"
$fmt = ""
if ($Hdr) {
    $gain = (80.0 / $SdrWhite).ToString("0.######", $inv)      # scRGB 1.0 = 80 nits; SDR white sits at SdrWhite / 80
    $lin = "color_trc=linear:color_primaries=bt709:colorspace=gbr:range=pc"
    $one = "hwdownload,format=rgbaf16le,setparams=$lin," +
           "libplacebo=w=1280:h=720:${lin}:tonemapping=clip:gamut_mode=clip:format=gbrpf32le," +
           "colorchannelmixer=rr=${gain}:gg=${gain}:bb=${gain}," +
           "zscale=tin=linear:t=iec61966-2-1:pin=bt709:p=bt709:min=gbr:m=gbr:rin=pc:r=pc,format=bgra"
    $fmt = ":output_fmt=rgbaf16"
}
$chains = @()
for ($k = 0; $k -lt 3; $k++) { $chains += "[$k]$one[s$k]" }
$graph = ($chains -join ";") + ";[s0][s1][s2]hstack=inputs=3[v]"

Write-Host "waiting for rFactor 2 ..."
while (-not (Get-Process -Name "rFactor2*" -ErrorAction SilentlyContinue)) { Start-Sleep 2 }
Write-Host "capturing to $dir (one still every $Every s); stops when rFactor 2 closes"
if ($Hdr) { Write-Host "HDR capture: SDR white $SdrWhite nits" }
$chunk = 0
while (Get-Process -Name "rFactor2*" -ErrorAction SilentlyContinue) {
    $chunk++
    $pattern = Join-Path $dir ("c{0:000}_%03d.jpg" -f $chunk)
    # chunk start time: still k of chunk c was taken (k-1) * Every s after it (windows/lap_sheets.py
    # joins this with the lap distance logged by windows/rf2_state.py)
    $start = [DateTimeOffset]::Now
    Add-Content (Join-Path $dir "chunks.csv") ("{0},{1:yyyy-MM-ddTHH:mm:ss.fff},{2}" -f $chunk, $start.LocalDateTime, $Every)
    # shared clock: seconds since one tick before the chunk start, so tick k (= file number k) is start + (k-1) * Every
    $base = [int64]($start.ToUnixTimeMilliseconds() * 1000 - $Every * 1000000)
    $in = @()
    for ($k = 0; $k -lt 3; $k++) {
        $src = "ddagrab=output_idx=$($idx[$k]):framerate=$($Grab.ToString($inv))$fmt," +
               "setpts=(RTCTIME-$base)/(TB*1000000),fps=fps=1/$($Every.ToString($inv)):round=up"
        $in += @("-f", "lavfi", "-i", $src)
    }
    # -copyts keeps the shared clock through ffmpeg (else each input restarts at 0); -t 60 is then 60 s of that clock;
    # -frame_pts names each still by its tick; passthrough: no copies to fill a missed tick
    & $ff -hide_banner -loglevel error -y -copyts @in -filter_complex $graph -map "[v]" -t 60 -fps_mode passthrough `
        -frame_pts 1 -q:v 3 $pattern
}
$n = (Get-ChildItem $dir -Filter *.jpg).Count
Write-Host "done: $n stills in $dir"
