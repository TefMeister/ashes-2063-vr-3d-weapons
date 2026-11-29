# ashes_shot.ps1 - start Ashes 2063 flat in a window, wait for the map, type console commands, take screen pictures.
# Made 2026-11-29 (Workshop) after doing these steps by hand three times.
#   powershell -File ashes_shot.ps1 -Launcher "<game>\Play ....bat" -Map MAP01 -Out <folder> `
#       -Steps "summon PistolThug 180","SHOT:thug","kill monsters","WAIT:3","SHOT:dead"
# A step is a console command, "SHOT:<name>" (picture of the window), or "WAIT:<seconds>".
# Why a screen copy: the game draws with OpenGL, so PrintWindow gives a black picture; +wait/+screenshot on the command
# line did not run either. CopyFromScreen of the window, brought to the front, works.
# Note: this shell sets NoDefaultCurrentDirectoryInExePath=1, so launchers must call other .bat files by full path.
# -Extra: more engine arguments, e.g. -file "<a test pk3>". Console commands typed with SendKeys did NOT reach the game
# (2026-11-29: nothing in the log); drive a test with a small ZScript pack (tools\thug_preview) instead.
param([string]$Launcher, [string]$Map = "MAP01", [string]$Out, [string[]]$Steps = @(), [string]$Extra = "", [switch]$Leave)
$ErrorActionPreference = "Stop"
$game = Split-Path $Launcher -Parent
$log = Join-Path $Out "game.log"
New-Item -ItemType Directory -Force $Out | Out-Null
Remove-Item $log -ErrorAction SilentlyContinue
Add-Type -AssemblyName System.Drawing, System.Windows.Forms
Add-Type @"
using System; using System.Runtime.InteropServices;
public class AshWin { [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
[DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
public struct RECT { public int L,T,R,B; } }
"@
Start-Process -FilePath cmd.exe -WorkingDirectory $game -WindowStyle Minimized -ArgumentList `
    "/c `"`"$Launcher`" $Extra +vr_mode 0 +vid_fullscreen 0 +logfile `"$log`" +map $Map`""
$t = 0
while ($t -lt 120) { Start-Sleep 2; $t += 2
    if ((Test-Path $log) -and (Select-String -Path $log -Pattern "^$Map - |Script error|Execution could not" -Quiet)) { break } }
if (-not (Test-Path $log) -or -not (Select-String -Path $log -Pattern "^$Map - " -Quiet)) {
    "MAP NOT LOADED after $t s"
    if (Test-Path $log) { Select-String -Path $log -Pattern "Script error" -Context 0,1 | Select-Object -First 6 | ForEach-Object { $_.ToString() } }
    Get-Process gzdoomvr -ErrorAction SilentlyContinue | Stop-Process -Force      # the error box would hold it open
    exit 1 }
Start-Sleep 3
$p = Get-Process gzdoomvr | Select-Object -First 1
function Focus { [AshWin]::SetForegroundWindow($p.MainWindowHandle) | Out-Null; Start-Sleep -Milliseconds 400 }
function Shot($name) {
    Focus; $r = New-Object AshWin+RECT; [AshWin]::GetWindowRect($p.MainWindowHandle, [ref]$r) | Out-Null
    $b = New-Object System.Drawing.Bitmap ($r.R - $r.L), ($r.B - $r.T)
    [System.Drawing.Graphics]::FromImage($b).CopyFromScreen($r.L, $r.T, 0, 0, $b.Size)
    $f = Join-Path $Out "$name.png"; $b.Save($f); "shot $f" }
foreach ($s in $Steps) {
    if ($s -like "SHOT:*") { Shot $s.Substring(5) }
    elseif ($s -like "WAIT:*") { Start-Sleep -Seconds ([double]$s.Substring(5)) }
    else { Focus; [System.Windows.Forms.SendKeys]::SendWait("``"); Start-Sleep -Milliseconds 300
           [System.Windows.Forms.SendKeys]::SendWait(($s -replace '([+^%~(){}\[\]])', '{$1}') + "{ENTER}")
           Start-Sleep -Milliseconds 300; [System.Windows.Forms.SendKeys]::SendWait("``"); Start-Sleep -Milliseconds 500 } }
if (-not $Leave) { $p.CloseMainWindow() | Out-Null; Start-Sleep 4; if (-not $p.HasExited) { Stop-Process -Id $p.Id -Force } }
Select-String -Path $log -Pattern "error|warning|could not|unknown" | Where-Object { $_.Line -notmatch 'GL_EXT' } |
    Select-Object -First 15 | ForEach-Object { "log: " + $_.Line }
