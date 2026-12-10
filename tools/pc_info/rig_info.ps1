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
# Each screen's real mode (EnumDisplaySettings) and HDR state (DisplayConfig), through a little C#.
Add-Type -TypeDefinition @"
using System; using System.Runtime.InteropServices;
public static class RigDisp {
  [StructLayout(LayoutKind.Sequential, CharSet=CharSet.Unicode)] public struct DEVMODE {
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst=32)] public string dmDeviceName;
    public short dmSpecVersion, dmDriverVersion, dmSize, dmDriverExtra; public int dmFields;
    public int dmPositionX, dmPositionY, dmDisplayOrientation, dmDisplayFixedOutput;
    public short dmColor, dmDuplex, dmYResolution, dmTTOption, dmCollate;
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst=32)] public string dmFormName;
    public short dmLogPixels; public int dmBitsPerPel, dmPelsWidth, dmPelsHeight, dmDisplayFlags, dmDisplayFrequency;
    public int dmICMMethod, dmICMIntent, dmMediaType, dmDitherType, dmReserved1, dmReserved2, dmPanningWidth, dmPanningHeight; }
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern bool EnumDisplaySettings(string dev, int mode, ref DEVMODE dm);
  public static string Mode(string dev) { DEVMODE d = new DEVMODE(); d.dmSize = (short)Marshal.SizeOf(typeof(DEVMODE));
    if (!EnumDisplaySettings(dev, -1, ref d)) return "?"; return d.dmPelsWidth + " x " + d.dmPelsHeight + " at " + d.dmDisplayFrequency + " Hz, " + d.dmBitsPerPel + "-bit"; }
  [StructLayout(LayoutKind.Sequential)] public struct LUID { public uint Low; public int High; }
  [StructLayout(LayoutKind.Sequential)] public struct PATH { public LUID sA; public uint sId, sMode, sFlags; public LUID tA; public uint tId, tMode, tech, rot, scal, rn, rd, scan; public int avail; public uint tFlags, flags; }
  [StructLayout(LayoutKind.Sequential)] public struct MODE { public uint type, id; public LUID a; [MarshalAs(UnmanagedType.ByValArray, SizeConst=48)] public byte[] info; }
  [StructLayout(LayoutKind.Sequential)] public struct COLOR { public uint type, size; public LUID a; public uint id, value, enc, bits; }
  [DllImport("user32.dll")] public static extern int GetDisplayConfigBufferSizes(uint f, out uint np, out uint nm);
  [DllImport("user32.dll")] public static extern int QueryDisplayConfig(uint f, ref uint np, [Out] PATH[] p, ref uint nm, [Out] MODE[] m, IntPtr t);
  [DllImport("user32.dll")] public static extern int DisplayConfigGetDeviceInfo(ref COLOR c);
  public static string Hdr() { uint np, nm; if (GetDisplayConfigBufferSizes(2, out np, out nm) != 0) return "?";
    PATH[] p = new PATH[np]; MODE[] m = new MODE[nm]; if (QueryDisplayConfig(2, ref np, p, ref nm, m, IntPtr.Zero) != 0) return "?";
    string s = ""; for (int i = 0; i < np; i++) { COLOR c = new COLOR(); c.type = 9; c.size = (uint)Marshal.SizeOf(typeof(COLOR)); c.a = p[i].tA; c.id = p[i].tId;
      if (DisplayConfigGetDeviceInfo(ref c) == 0) s += "screen " + i + ": HDR " + (((c.value & 2) != 0) ? "on" : "off") + (((c.value & 1) != 0) ? "" : " (not supported)") + "; ";
    } return s; }
}
"@
Add-Type -AssemblyName System.Windows.Forms
foreach ($s in [System.Windows.Forms.Screen]::AllScreens) {
    Add ("{0}: {1}, desktop position ({2}, {3}){4}" -f $s.DeviceName, [RigDisp]::Mode($s.DeviceName), $s.Bounds.X, $s.Bounds.Y,
        $(if ($s.Primary) { ", primary" } else { "" }))
}
Add ("HDR: " + [RigDisp]::Hdr())
$dpi = (Get-ItemProperty "HKCU:\Control Panel\Desktop\WindowMetrics" -Name AppliedDPI).AppliedDPI
if ($dpi) { Add ("Windows display scaling (main screen): {0}%" -f [math]::Round($dpi / 96 * 100)) }
$sizes = @{}
foreach ($b in Get-CimInstance -Namespace root\wmi WmiMonitorBasicDisplayParams) { $sizes[$b.InstanceName] = $b }
foreach ($m in Get-CimInstance -Namespace root\wmi WmiMonitorID) {
    $name = -join ($m.UserFriendlyName | Where-Object { $_ } | ForEach-Object { [char]$_ })
    $b = $sizes[$m.InstanceName]
    $size = if ($b -and $b.MaxHorizontalImageSize) {
        $diag = [math]::Sqrt([math]::Pow($b.MaxHorizontalImageSize, 2) + [math]::Pow($b.MaxVerticalImageSize, 2)) / 2.54
        ", picture {0} x {1} cm (about {2:N0} inch)" -f $b.MaxHorizontalImageSize, $b.MaxVerticalImageSize, $diag } else { "" }
    Add "Monitor: $name$size"
}

Head "Wheel, pedals and other game controllers"
$oem = "HKCU:\System\CurrentControlSet\Control\MediaProperties\PrivateProperties\Joystick\OEM"
$oemLM = "HKLM:\SYSTEM\CurrentControlSet\Control\MediaProperties\PrivateProperties\Joystick\OEM"
$seen = @{}
foreach ($dev in Get-PnpDevice -PresentOnly -Class HIDClass, USB) {
    if ($dev.InstanceId -match 'VID_([0-9A-F]{4})&PID_([0-9A-F]{4})') {
        $key = "VID_$($matches[1])&PID_$($matches[2])"
        if ($seen[$key]) { continue }
        $n = (Get-ItemProperty "$oem\$key" -Name OEMName).OEMName
        if (-not $n) { $n = (Get-ItemProperty "$oemLM\$key" -Name OEMName).OEMName }
        if ($n) { $seen[$key] = 1; Add "$n ($key)" }
    }
}
if ($seen.Count -eq 0) { Add "None found by name (rF2's Controller.JSON below may still list them)." }

Head "Sound output"
foreach ($a in Get-CimInstance Win32_SoundDevice | Where-Object { $_.Status -eq "OK" }) { Add $a.Name }

Head "Background apps that can cost frame rate (checked against a fixed list of names)"
$watch = "SimHub*", "CrewChief*", "Discord", "Overwolf", "NVIDIA Share", "nvcontainer", "RTSS", "MSIAfterburner",
         "GameOverlayUI", "GameBar", "obs64", "iCUE", "ArmouryCrate*", "wallpaper64", "RadeonSoftware", "AMDRSServ",
         "Medal", "Spotify", "TrackIR*", "SRS*", "Moza*", "Simucube*", "Fanatec*", "SimPro*", "Sim Dashboard*"
$found = Get-Process | Where-Object { $n = $_.ProcessName; $watch | Where-Object { $n -like $_ } } | Select-Object -ExpandProperty ProcessName -Unique
Add $(if ($found) { $found -join ", " } else { "none of the listed apps running" })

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
    $acf = Join-Path (Split-Path (Split-Path $rf2)) "appmanifest_365960.acf"
    if (Test-Path $acf) {
        $beta = (Select-String -Path $acf -Pattern '"BetaKey"\s+"([^"]*)"').Matches.Groups[1].Value
        Add "Steam branch: $(if ($beta) { $beta } else { 'default (stable)' })"
    }
    foreach ($kind in "Locations", "Vehicles") {
        $dir = Join-Path $rf2 "Installed\$kind"
        if (Test-Path $dir) {
            $names = (Get-ChildItem $dir -Directory | Select-Object -ExpandProperty Name) -join ", "
            Add ""; Add "Installed $($kind.ToLower()): $names"
        }
    }
    $plug = Join-Path $rf2 "UserData\player\CustomPluginVariables.JSON"
    if (Test-Path $plug) {
        $pj2 = Get-Content $plug -Raw | ConvertFrom-Json
        $on = $pj2.PSObject.Properties | Where-Object { $_.Value.' Enabled' -eq 1 } | Select-Object -ExpandProperty Name
        Add ""; Add "Plugins enabled: $(if ($on) { $on -join ', ' } else { 'none' })"
    }
    $cj = Join-Path $rf2 "UserData\player\Controller.JSON"
    if (Test-Path $cj) {
        $c = Get-Content $cj -Raw | ConvertFrom-Json
        Add ""; Add "-- Controller.JSON: force feedback and steering --"
        foreach ($sec in $c.PSObject.Properties) {
            if ($sec.Value -isnot [System.Management.Automation.PSCustomObject]) { continue }
            foreach ($prop in $sec.Value.PSObject.Properties) {
                if ($prop.Name -match 'FFB|Force|Steering|Rotation|Lock|Effects|Deadzone|Sensitivity' -and $prop.Name -notmatch '#' -and
                    $prop.Value -isnot [System.Management.Automation.PSCustomObject]) { Add "$($sec.Name) / $($prop.Name) = $($prop.Value)" }
            }
        }
    }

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
