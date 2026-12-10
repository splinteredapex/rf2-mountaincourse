# rig_info.ps1: what the Snaefell track project needs to know about an rFactor 2 PC.
# Read-only: it changes nothing and installs nothing. Collects hardware, screens, the drive rF2 is on,
# and rF2's graphics settings. No user names, serial numbers or network details.
# Writes rig_info_<date>.txt to the Desktop. Run it with rig_info.bat (double-click).

$ErrorActionPreference = "SilentlyContinue"
$out = New-Object System.Collections.Generic.List[string]
function Add($s) { $out.Add([string]$s) }
function Head($s) { Add ""; Add "== $s ==" }

Add "rFactor 2 rig information, $(Get-Date -Format 'yyyy-MM-dd HH:mm')"

Head "Windows"
$os = Get-CimInstance Win32_OperatingSystem
Add "$($os.Caption) $($os.Version) ($($os.OSArchitecture))"
Add "Power plan: $((powercfg /getactivescheme) -replace '^.*\(|\).*$','')"
$gm = (Get-ItemProperty "HKCU:\Software\Microsoft\GameBar" -Name AutoGameModeEnabled).AutoGameModeEnabled
Add "Game Mode: $(if ($gm -eq 0) {'off'} else {'on (default)'})"
$hags = (Get-ItemProperty "HKLM:\SYSTEM\CurrentControlSet\Control\GraphicsDrivers" -Name HwSchMode).HwSchMode
Add "Hardware-accelerated GPU scheduling: $(switch ($hags) { 2 {'on'} 1 {'off'} default {'default'} })"

Head "CPU"
foreach ($c in Get-CimInstance Win32_Processor) {
    Add "$($c.Name.Trim()): $($c.NumberOfCores) cores, $($c.NumberOfLogicalProcessors) threads, max $($c.MaxClockSpeed) MHz"
}

Head "Memory"
$mods = Get-CimInstance Win32_PhysicalMemory
$total = ($mods | Measure-Object Capacity -Sum).Sum / 1GB
Add ("{0:N0} GB in {1} modules, {2} MT/s" -f $total, @($mods).Count, (($mods | Select-Object -First 1).ConfiguredClockSpeed))

Head "Graphics cards"
# AdapterRAM is capped at 4 GB in WMI, so VRAM is read from the driver's registry entries instead.
$vram = @{}
Get-ChildItem "HKLM:\SYSTEM\ControlSet001\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}" | ForEach-Object {
    $p = Get-ItemProperty $_.PSPath
    if ($p.DriverDesc -and $p.'HardwareInformation.qwMemorySize') { $vram[$p.DriverDesc] = [int64]$p.'HardwareInformation.qwMemorySize' }
}
foreach ($g in Get-CimInstance Win32_VideoController) {
    $mem = if ($vram[$g.Name]) { "{0:N0} GB" -f ($vram[$g.Name] / 1GB) } else { "{0:N0} GB (may be capped)" -f ($g.AdapterRAM / 1GB) }
    Add "$($g.Name): $mem VRAM, driver $($g.DriverVersion) ($(([datetime]$g.DriverDate).ToString('yyyy-MM-dd')))"
}

Head "Screens"
Add-Type -AssemblyName System.Windows.Forms
foreach ($s in [System.Windows.Forms.Screen]::AllScreens) {
    Add ("{0}: {1} x {2} at ({3}, {4}){5}" -f $s.DeviceName, $s.Bounds.Width, $s.Bounds.Height, $s.Bounds.X, $s.Bounds.Y,
        $(if ($s.Primary) { ", primary" } else { "" }))
}
foreach ($g in Get-CimInstance Win32_VideoController) {
    if ($g.CurrentRefreshRate) { Add "$($g.Name): current $($g.CurrentHorizontalResolution) x $($g.CurrentVerticalResolution) at $($g.CurrentRefreshRate) Hz" }
}
foreach ($m in Get-CimInstance -Namespace root\wmi WmiMonitorID) {
    $name = -join ($m.UserFriendlyName | Where-Object { $_ } | ForEach-Object { [char]$_ })
    if ($name) { Add "Monitor: $name" }
}

Head "Drives"
foreach ($d in Get-PhysicalDisk) {
    Add ("{0}: {1}, {2}, {3:N0} GB" -f $d.FriendlyName, $d.MediaType, $d.BusType, ($d.Size / 1GB))
}
foreach ($v in Get-Volume | Where-Object { $_.DriveLetter }) {
    $disk = (Get-Partition -DriveLetter $v.DriveLetter | Get-Disk).FriendlyName
    Add ("{0}: {1:N0} GB free of {2:N0} GB, on {3}" -f $v.DriveLetter, ($v.SizeRemaining / 1GB), ($v.Size / 1GB), $disk)
}

Head "rFactor 2"
$rf2 = $null
$steam = (Get-ItemProperty "HKCU:\Software\Valve\Steam" -Name SteamPath).SteamPath
$libs = @()
if ($steam) {
    $libs += $steam
    $vdf = Join-Path $steam "steamapps\libraryfolders.vdf"
    if (Test-Path $vdf) { $libs += (Select-String -Path $vdf -Pattern '"path"\s+"([^"]+)"' | ForEach-Object { $_.Matches[0].Groups[1].Value -replace '\\\\', '\' }) }
}
foreach ($l in $libs | Select-Object -Unique) {
    $p = Join-Path $l "steamapps\common\rFactor 2"
    if (Test-Path $p) { $rf2 = $p; break }
}
if (-not $rf2) {
    Add "rFactor 2 not found in the Steam libraries."
} else {
    $drive = (Get-Item $rf2).PSDrive.Name
    $disk = (Get-Partition -DriveLetter $drive | Get-Disk)
    $pd = Get-PhysicalDisk | Where-Object { $_.DeviceId -eq [string]$disk.Number }
    Add "Installed on drive ${drive}: ($($disk.FriendlyName), $($pd.MediaType), $($pd.BusType))"
    $build = Get-Content (Join-Path $rf2 "Core\Version.txt") -First 1
    if ($build) { Add "Version: $build" }

    $ini = Join-Path $rf2 "UserData\Config_DX11.ini"
    if (Test-Path $ini) {
        Add ""
        Add "-- Config_DX11.ini (resolution, anti-aliasing, window mode) --"
        Get-Content $ini | Where-Object { $_ -and $_ -notmatch '^\s*//' } | ForEach-Object { Add $_ }
    }
    $pj = Join-Path $rf2 "UserData\player\player.JSON"
    if (Test-Path $pj) {
        $j = Get-Content $pj -Raw | ConvertFrom-Json
        foreach ($sec in "Graphic Options", "Race Conditions") {
            $o = $j.$sec
            if (-not $o) { continue }
            Add ""
            Add "-- player.JSON: $sec --"
            foreach ($prop in $o.PSObject.Properties) {
                if ($prop.Name -notmatch '#' -and $prop.Value -isnot [System.Management.Automation.PSCustomObject]) {
                    Add "$($prop.Name) = $($prop.Value)"
                }
            }
        }
    }
    $mods = Join-Path $rf2 "Installed\Locations"
    if (Test-Path $mods) { Add ""; Add "Installed tracks: $(@(Get-ChildItem $mods -Directory).Count)" }
}

$file = Join-Path ([Environment]::GetFolderPath("Desktop")) ("rig_info_{0}.txt" -f (Get-Date -Format "yyyyMMdd_HHmm"))
$out | Set-Content -Path $file -Encoding UTF8
Write-Host ($out -join "`n")
Write-Host ""
Write-Host "Saved to $file"
Write-Host "Please also note: the frame rate you are happy with, how many AI cars you usually run,"
Write-Host "and if you can, the fps of a busy track (e.g. the Nordschleife) on this PC."
